"""End-to-end controls for the narrowly scoped DatabaseFailure cache adapter."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
import time
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

import database_failure_compile_cache as adapter
from database_failure_compile_cache import (
    OUTPUT,
    SOURCE,
    _sterile_environment,
    compile_database_failure,
    inputs_for_database_failure,
)


def _original_compile(lean: Path, output: Path) -> None:
    subprocess.run(
        [lean, "-o", output / OUTPUT, SOURCE.name],
        cwd=SOURCE.parent,
        env=_sterile_environment(),
        check=True,
        capture_output=True,
        text=True,
    )


def _dependent_check(lean: Path, package: Path, root: Path) -> None:
    root.mkdir()
    dependent = root / "Dependent.lean"
    dependent.write_text(
        "import DatabaseFailure\n"
        "open Anechoic.Programmatic\n"
        "#check DatabaseFailure.valid\n",
        encoding="utf-8",
    )
    subprocess.run(
        [lean, "-DwarningAsError=true", dependent.name],
        cwd=root,
        env={**_sterile_environment(), "LEAN_PATH": str(package)},
        check=True,
        capture_output=True,
        text=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", type=Path, required=True)
    args = parser.parse_args()
    lean = args.lean.resolve(strict=True)

    with TemporaryDirectory(prefix="database-failure-cache-checks-") as temporary:
        root = Path(temporary)
        direct, cold, warm = root / "direct", root / "cold", root / "warm"
        direct_warm, warm_repeat = root / "direct-warm", root / "warm-repeat"
        direct.mkdir()

        direct_started = time.perf_counter()
        inputs_for_database_failure(lean)
        _original_compile(lean, direct)
        direct_seconds = time.perf_counter() - direct_started

        cold_started = time.perf_counter()
        cold_result = compile_database_failure(lean, root / "cache", cold)
        cold_seconds = time.perf_counter() - cold_started
        warm_started = time.perf_counter()
        warm_result = compile_database_failure(lean, root / "cache", warm)
        warm_seconds = time.perf_counter() - warm_started

        expanded = root / "ExpandedDatabaseFailure.lean"
        expanded.write_bytes(SOURCE.read_bytes() + b"\ndef expanded : Nat := 1\n")
        reviewed_source = adapter.SOURCE
        try:
            adapter.SOURCE = expanded
            try:
                inputs_for_database_failure(lean, source=expanded)
            except ValueError as error:
                assert "source changed" in str(error)
            else:
                raise AssertionError("Accepted an expanded source for caching")
        finally:
            adapter.SOURCE = reviewed_source

        inputs = inputs_for_database_failure(lean)
        altered_artifact = root / "altered-Init.olean"
        original_artifact = lean.parent.parent / inputs.dependencies[0].path
        altered_artifact.write_bytes(original_artifact.read_bytes() + b"changed")
        with altered_artifact.open("rb") as stream:
            altered_sha256 = hashlib.file_digest(stream, "sha256").hexdigest()
        altered_dependency = replace(
            inputs.dependencies[0], sha256=altered_sha256
        )
        assert inputs.key != replace(
            inputs, dependencies=(altered_dependency,)
        ).key

        direct_output = (direct / OUTPUT).read_bytes()
        assert direct_output == (cold / OUTPUT).read_bytes()
        assert direct_output == (warm / OUTPUT).read_bytes()
        assert not cold_result.hit and warm_result.hit
        _dependent_check(lean, warm, root / "dependent")

        direct_warm.mkdir()
        direct_warm_started = time.perf_counter()
        inputs_for_database_failure(lean)
        _original_compile(lean, direct_warm)
        direct_warm_seconds = time.perf_counter() - direct_warm_started
        warm_repeat_started = time.perf_counter()
        warm_repeat_result = compile_database_failure(
            lean, root / "cache", warm_repeat
        )
        warm_repeat_seconds = time.perf_counter() - warm_repeat_started
        assert warm_repeat_result.hit
        assert direct_output == (direct_warm / OUTPUT).read_bytes()
        assert direct_output == (warm_repeat / OUTPUT).read_bytes()

        print(
            "PASS DatabaseFailure adapter: "
            f"initial_direct_seconds={direct_seconds:.6f} "
            f"cold_total_seconds={cold_seconds:.6f} "
            f"first_warm_seconds={warm_seconds:.6f} "
            f"repeat_direct_seconds={direct_warm_seconds:.6f} "
            f"repeat_warm_seconds={warm_repeat_seconds:.6f}"
        )


if __name__ == "__main__":
    main()
