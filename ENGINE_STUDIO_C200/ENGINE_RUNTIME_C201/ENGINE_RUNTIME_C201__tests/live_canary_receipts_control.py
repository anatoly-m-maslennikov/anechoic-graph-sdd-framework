"""Disposable receipt controls using an existing generated Stage 1 plan."""

import argparse
import json
import subprocess
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from . import stage1_effect_cases
from .live_canary_receipts import CanaryReceiptError, verify_receipts

_IMAGE = "sha256:" + "a" * 64


def _run(*args, cwd):
    return subprocess.run(
        args, cwd=cwd, check=True, capture_output=True, text=True
    )


def _git_repository(root):
    _run("git", "init", "-q", cwd=root)
    _run(
        "git",
        "config",
        "user.email",
        "canary-control@example.invalid",
        cwd=root,
    )
    _run("git", "config", "user.name", "Canary Control", cwd=root)
    (root / "frozen.txt").write_text("frozen\n", encoding="utf-8")
    _run("git", "add", "frozen.txt", cwd=root)
    _run("git", "commit", "-qm", "frozen", cwd=root)
    return _run("git", "rev-parse", "HEAD", cwd=root).stdout.strip()


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _receipts(root, revision, generated_plan, native_plan):
    build, smoke = root / "build", root / "smoke"
    build.mkdir()
    smoke.mkdir()
    _write(build / "source.revision", revision + "\n")
    _run(
        "git",
        "clone",
        "-q",
        str(root / "source"),
        str(build / "source"),
        cwd=root,
    )
    for name in (
        "static-resource-caps.exit",
        "static.exit",
        "release-spec.exit",
        "native-case-generation.exit",
        "case-source-bindings.exit",
        "local-tools.exit",
        "functional-process.exit",
        "build.exit",
    ):
        _write(build / name, "0\n")
    (build / "stage1-native-startup-cases.json").write_bytes(native_plan)
    name = json.loads(native_plan)["cases"][0]["case_id"]
    _write(
        build / "functional-process.json",
        json.dumps(
            {
                "phase": "functional-process",
                "status": "passed",
                "exit_code": 0,
                "checked_manifest": [
                    {"name": name, "generated_case_sha256": sha256(native_plan).hexdigest()}
                ],
                "commands": [
                    {"name": name, "status": "passed", "exit_code": 0}
                ],
            }
        ),
    )
    _write(build / "local-tools" / "launcher.exit", "0\n")
    (build / "stage1-effect-cases.json").write_bytes(generated_plan)
    cases = stage1_effect_cases.Stage1EffectCases.load(
        build / "stage1-effect-cases.json"
    )
    _write(
        build / "local-tools" / "verified-effect-cases.json",
        json.dumps(
            {
                "schema": "stage1-mcp-effect-cases/v1",
                "plan_sha256": cases.plan_sha256,
                "verified_case_ids": list(cases.cases),
            }
        )
        + "\n",
    )
    for path in (
        build / "build.iid",
        build / "image.id",
        smoke / "image.id",
        smoke / "stage1-smoke.image",
    ):
        _write(path, _IMAGE + "\n")
    _write(
        smoke / "verified-effect-cases.json",
        json.dumps(
            {
                "schema": "stage1-mcp-effect-cases/v1",
                "plan_sha256": cases.plan_sha256,
                "verified_case_ids": list(cases.cases),
            }
        )
        + "\n",
    )
    _write(smoke / "container.exit", "0\n")
    for name in ("container.log", "container.removed", "smoke.log"):
        _write(smoke / name, "recorded\n")
    return build, smoke


def _expect_failure(build, smoke, source, needle):
    try:
        verify_receipts(build, smoke, source)
    except CanaryReceiptError as error:
        if needle not in str(error):
            raise AssertionError(
                f"Expected {needle!r}, got {error!s}"
            ) from error
    else:
        raise AssertionError("Invalid receipt set was accepted")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("effect_cases", type=Path)
    parser.add_argument("native_cases", type=Path)
    args = parser.parse_args()
    generated_plan = args.effect_cases.read_bytes()
    native_plan = args.native_cases.read_bytes()
    with TemporaryDirectory(prefix="studio-canary-receipts-") as temporary:
        root = Path(temporary)
        source = root / "source"
        source.mkdir()
        revision = _git_repository(source)
        build, smoke = _receipts(root, revision, generated_plan, native_plan)
        cases = stage1_effect_cases.Stage1EffectCases.load(
            build / "stage1-effect-cases.json"
        )
        observed = verify_receipts(build, smoke, source)
        if (observed.source_revision, observed.image_id) != (revision, _IMAGE):
            raise AssertionError(
                "Verified receipt identity differs from written evidence"
            )
        for name in ("native-case-generation.exit", "case-source-bindings.exit"):
            gate = build / name
            gate.unlink()
            _expect_failure(build, smoke, source, name)
            _write(gate, "1\n")
            _expect_failure(build, smoke, source, name)
            _write(gate, "0\n")
        _write(build / "source.revision", "b" * 40 + "\n")
        _expect_failure(
            build, smoke, source, "selected source checkout differs"
        )
        _write(build / "source.revision", revision + "\n")
        _write(build / "build.iid", "sha256:" + "b" * 64 + "\n")
        _expect_failure(build, smoke, source, "build.iid and image.id")
        _write(build / "build.iid", _IMAGE + "\n")
        _write(smoke / "stage1-smoke.image", "sha256:" + "b" * 64 + "\n")
        _expect_failure(build, smoke, source, "stage1-smoke.image differs")
        _write(smoke / "stage1-smoke.image", _IMAGE + "\n")
        _write(
            smoke / "verified-effect-cases.json",
            json.dumps(
                {
                    "schema": "stage1-mcp-effect-cases/v1",
                    "plan_sha256": "0" * 64,
                    "verified_case_ids": list(cases.cases),
                }
            )
            + "\n",
        )
        _expect_failure(
            build, smoke, source, "smoke verified-effect-cases receipt"
        )
        _write(
            smoke / "verified-effect-cases.json",
            json.dumps(
                {
                    "schema": "stage1-mcp-effect-cases/v1",
                    "plan_sha256": cases.plan_sha256,
                    "verified_case_ids": list(cases.cases),
                }
            )
            + "\n",
        )
        (smoke / "verified-effect-cases.json").unlink()
        _expect_failure(
            build, smoke, source, "smoke verified-effect-cases receipt is not readable JSON"
        )
        _write(
            smoke / "verified-effect-cases.json",
            json.dumps(
                {
                    "schema": "stage1-mcp-effect-cases/v1",
                    "plan_sha256": cases.plan_sha256,
                    "verified_case_ids": list(cases.cases),
                }
            )
            + "\n",
        )
        generated_native = build / "stage1-native-startup-cases.json"
        generated_native.write_bytes(native_plan + b"\n")
        _expect_failure(build, smoke, source, "functional-process receipt has an unverified case")
        generated_native.write_bytes(native_plan)
        functional = build / "functional-process.json"
        original = functional.read_text()
        _write(functional, "{}\n")
        _expect_failure(build, smoke, source, "passing registered cases")
        _write(functional, original)
        (smoke / "container.removed").unlink()
        _expect_failure(build, smoke, source, "container.removed")
    print(
        "PASS disposable live-canary receipt controls reject incomplete or mismatched evidence"
    )


if __name__ == "__main__":
    main()
