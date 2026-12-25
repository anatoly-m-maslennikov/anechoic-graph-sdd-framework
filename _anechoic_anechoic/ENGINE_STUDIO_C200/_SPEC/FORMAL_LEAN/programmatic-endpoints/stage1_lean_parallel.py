#!/usr/bin/env python3
"""Compile a fixed, dependency-independent Stage 1 Lean group safely.

Workers receive immutable source/import paths and write only to private cache
roots.  The coordinator admits their .olean files to the verifier cache only
at the barrier.  Diagnostics are selected in declared order, so concurrency
cannot change the first reported failure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

# These two modules have no imports on one another.  The dependency edge is
# anechoic_model_types -> compiled_atom_model, so the latter remains serial.
GROUP = ("DatabaseFailure", "anechoic_model_types")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", required=True, type=Path)
    parser.add_argument("--source-root", required=True, type=Path)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--c213-package", required=True, type=Path)
    parser.add_argument("--mode", choices=("serial", "parallel"), default="parallel")
    parser.add_argument("--report", type=Path)
    return parser.parse_args()


def run_one(lean: Path, source_root: Path, c213_package: Path, private_cache: Path, module: str) -> dict[str, object]:
    source = source_root / f"{module}.lean"
    output = private_cache / f"{module}.olean"
    env = os.environ | {"LEAN_PATH": f"{private_cache}:{c213_package}"}
    started = time.monotonic()
    try:
        completed = subprocess.run(
            [str(lean), "-o", str(output), str(source)],
            cwd=source_root,
            env=env,
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError as error:
        return {
            "module": module,
            "source_sha256": digest(source),
            "exit_code": 1,
            "duration_seconds": round(time.monotonic() - started, 6),
            "stdout": "",
            "stderr": f"{error}\n",
        }
    record: dict[str, object] = {
        "module": module,
        "source_sha256": digest(source),
        "exit_code": completed.returncode,
        "duration_seconds": round(time.monotonic() - started, 6),
        "stdout": completed.stdout,
        "stderr": completed.stderr,
    }
    if completed.returncode == 0 and output.is_file():
        record["olean_sha256"] = digest(output)
    return record


def readable_file(path: Path, *, executable: bool = False) -> bool:
    try:
        return path.is_file() and os.access(path, os.X_OK if executable else os.R_OK)
    except OSError:
        return False


def main() -> int:
    args = parse_args()
    if not readable_file(args.lean, executable=True):
        raise SystemExit(f"Lean executable is unavailable: {args.lean}")
    if not readable_file(args.c213_package / "C213.olean"):
        raise SystemExit(f"C213 package is unavailable: {args.c213_package}")
    if any(not readable_file(args.source_root / f"{module}.lean") for module in GROUP):
        raise SystemExit("Stage 1 parallel group source is unavailable")

    try:
        args.cache.mkdir(parents=True, exist_ok=True)
        work = Path(tempfile.mkdtemp(prefix="stage1-lean-group-", dir=args.cache.parent))
    except OSError as error:
        raise SystemExit(f"Cannot create Stage 1 Lean cache: {error}") from error
    records: list[dict[str, object]] = []
    try:
        if args.mode == "serial":
            for module in GROUP:
                private_cache = work / module
                private_cache.mkdir()
                record = run_one(args.lean, args.source_root, args.c213_package, private_cache, module)
                records.append(record)
                if record["exit_code"] != 0:
                    break
        else:
            processes: list[tuple[str, subprocess.Popen[str], Path, float]] = []
            for module in GROUP:
                private_cache = work / module
                private_cache.mkdir()
                source = args.source_root / f"{module}.lean"
                output = private_cache / f"{module}.olean"
                env = os.environ | {"LEAN_PATH": f"{private_cache}:{args.c213_package}"}
                started = time.monotonic()
                process = subprocess.Popen(
                    [str(args.lean), "-o", str(output), str(source)], cwd=args.source_root,
                    env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                )
                processes.append((module, process, private_cache, started))
            completed = {}
            for module, process, private_cache, started in processes:
                stdout, stderr = process.communicate()
                completed[module] = {
                    "module": module, "source_sha256": digest(args.source_root / f"{module}.lean"),
                    "exit_code": process.returncode,
                    "duration_seconds": round(time.monotonic() - started, 6),
                    "stdout": stdout, "stderr": stderr,
                    **({"olean_sha256": digest(private_cache / f"{module}.olean")}
                       if process.returncode == 0 and (private_cache / f"{module}.olean").is_file() else {}),
                }
            records = [completed[module] for module in GROUP]

        report = {"group": list(GROUP), "mode": args.mode, "records": records}
        if args.report:
            args.report.write_text(json.dumps(report, sort_keys=True, separators=(",", ":")) + "\n")
        failed = next((record for record in records if record["exit_code"] != 0), None)
        if failed:
            sys.stdout.write(str(failed["stdout"]))
            sys.stderr.write(str(failed["stderr"]))
            exit_code = failed["exit_code"]
            assert isinstance(exit_code, int)
            return exit_code
        for record in records:
            module = str(record["module"])
            shutil.copy2(work / module / f"{module}.olean", args.cache / f"{module}.olean")
        return 0
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
