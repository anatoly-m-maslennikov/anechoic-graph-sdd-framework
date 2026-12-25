"""Run the narrow Studio-native Stage 1 functional process registry.

This runner is intentionally separate from the legacy host-module gate.  It
executes only registered Studio process commands and fails closed when a
required host-native artifact or bound evidence source is unavailable.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from time import monotonic
from uuid import uuid4

from ENGINE_STUDIO_C200.ENGINE_RUNTIME_C201.ENGINE_RUNTIME_C201__tests.startup_release_cases import (
    generate,
)


@dataclass(frozen=True)
class ProcessCase:
    """One executable, Spec-generated non-Static Stage 1 process check."""

    name: str
    command_module: str
    command_path: str
    authorities: tuple[dict, ...]
    bindings: tuple[dict, ...]
    required_artifacts: tuple[str, ...]


def _generated_bytes(root: Path) -> bytes:
    return (json.dumps(generate(root), sort_keys=True, separators=(",", ":")) + "\n").encode()


def generated_cases(root: Path, artifact: Path) -> tuple[ProcessCase, ...]:
    """Load only the fresh, byte-exact output of the Active-Spec generator."""
    try:
        raw = artifact.read_bytes()
        document = json.loads(raw)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        raise ValueError(f"Generated native case artifact is unreadable: {artifact}") from error
    expected = _generated_bytes(root)
    if raw != expected:
        raise ValueError("Generated native case artifact is stale, altered, or not current Active-Spec output")
    cases = document.get("cases") if document.get("schema") else None
    if not isinstance(cases, list) or len(cases) != 1:
        raise ValueError("Generated native case artifact does not contain one closed case")
    case = cases[0]
    required = {
        "case_id", "command_module", "command_path", "required_artifacts",
        "authorities", "owner_roster", "bindings",
    }
    if not isinstance(case, dict) or set(case) != required:
        raise ValueError("Generated native case has an invalid shape")
    if not all(isinstance(case[key], list) for key in ("required_artifacts", "authorities", "bindings")):
        raise ValueError("Generated native case has invalid collections")
    return (
        ProcessCase(
            case["case_id"],
            case["command_module"],
            case["command_path"],
            tuple(case["authorities"]),
            tuple(case["bindings"]),
            tuple(case["required_artifacts"]),
        ),
    )


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_manifest(root: Path, artifact: Path) -> list[dict]:
    """Return the generated case and its checked authority/binding digests."""
    artifact_sha256 = _digest(artifact)
    return [
        {
            "name": case.name,
            "command_module": case.command_module,
            "command_path": case.command_path,
            "command_sha256": _digest(root / case.command_path),
            "generated_case_artifact": str(artifact),
            "generated_case_sha256": artifact_sha256,
            "authorities": list(case.authorities),
            "bindings": list(case.bindings),
            "required_artifacts": list(case.required_artifacts),
        }
        for case in generated_cases(root, artifact)
    ]


def _preflight(root: Path, case: ProcessCase, binary: Path, atoms: Path) -> str | None:
    command = root / case.command_path
    if not command.is_file():
        return f"generated command is unavailable: {command}"
    if not binary.is_file() or not binary.stat().st_mode & 0o111:
        return f"required executable c202_binary is unavailable: {binary}"
    if not atoms.is_dir():
        return f"required Studio atoms directory is unavailable: {atoms}"
    return None


def run_registered_cases(
    root: Path, binary: Path, atoms: Path, artifact: Path
) -> tuple[int, list[dict]]:
    """Run every generated case once; unavailable prerequisites are failures."""
    rows = []
    for case in generated_cases(root, artifact):
        command = (
            sys.executable,
            "-B",
            "-m",
            case.command_module,
            str(binary),
            str(atoms),
            str(artifact),
        )
        started = monotonic()
        error = _preflight(root, case, binary, atoms)
        if error is not None:
            row = {
                "name": case.name,
                "command": list(command),
                "status": "failed",
                "exit_code": 1,
                "elapsed_seconds": round(monotonic() - started, 3),
                "stdout": "",
                "stderr": error,
            }
        else:
            result = subprocess.run(
                command,
                cwd=root,
                text=True,
                capture_output=True,
                check=False,
            )
            row = {
                "name": case.name,
                "command": list(command),
                "status": "passed" if result.returncode == 0 else "failed",
                "exit_code": result.returncode,
                "elapsed_seconds": round(monotonic() - started, 3),
                "stdout": result.stdout,
                "stderr": result.stderr,
            }
        rows.append(row)
        print(
            f"Functional process FINISH: {case.name}; exit={row['exit_code']}; "
            f"elapsed={row['elapsed_seconds']:.3f}s",
            flush=True,
        )
        print(row["stdout"], end="", flush=True)
        print(row["stderr"], end="", file=sys.stderr, flush=True)
    return (1 if any(row["status"] != "passed" for row in rows) else 0), rows


def _write_report(root: Path, report: dict, path: Path | None = None) -> Path:
    if path is None:
        directory = root / ".anechoic_tmp/test_reports"
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / (
            f"{datetime.now(UTC):%Y-%m-%d_%H-%M-%SZ}-"
            f"functional-process-{uuid4().hex}.json"
        )
    with path.open("x", encoding="utf-8") as output:
        json.dump(report, output, indent=2)
        output.write("\n")
    return path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--c202-binary", type=Path, required=True)
    parser.add_argument("--studio-atoms", type=Path, required=True)
    parser.add_argument("--generated-cases", type=Path, required=True)
    parser.add_argument("--report", type=Path)
    arguments = parser.parse_args(argv)
    if arguments.report is not None and arguments.report.exists():
        parser.error("Studio functional report already exists")
    root = arguments.project_root.resolve(strict=True)
    binary = arguments.c202_binary.resolve(strict=False)
    atoms = arguments.studio_atoms.resolve(strict=False)
    artifact = arguments.generated_cases.resolve(strict=False)
    started = datetime.now(UTC)
    clock = monotonic()
    status, commands = run_registered_cases(root, binary, atoms, artifact)
    report = {
        "started_at": started.isoformat(),
        "phase": "functional-process",
        "target_elapsed_seconds": 900,
        "checked_manifest": checked_manifest(root, artifact),
        "commands": commands,
        "exit_code": status,
        "elapsed_seconds": round(monotonic() - clock, 3),
        "status": "passed" if status == 0 else "failed",
    }
    path = _write_report(root, report, arguments.report)
    print(f"Functional process report: {path}", file=sys.stderr, flush=True)
    return status


if __name__ == "__main__":
    raise SystemExit(main())
