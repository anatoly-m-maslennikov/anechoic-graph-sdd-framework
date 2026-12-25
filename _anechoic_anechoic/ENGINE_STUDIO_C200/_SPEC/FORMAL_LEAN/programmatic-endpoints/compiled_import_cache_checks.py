"""Focused controls for the compiled-import cache helper.

Run with the pinned Lean executable, for example:
  python3 compiled_import_cache_checks.py --lean /absolute/path/to/lean
"""

from __future__ import annotations

import argparse
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from compiled_import_cache import (
    CacheCorruptionError,
    CompiledImportCache,
    CompileInputs,
)


def _inputs(
    lean: Path,
    root: Path,
    *,
    flags: tuple[str, ...] = (),
    outputs: tuple[str, ...] = ("Imported.olean", "Foundation.olean"),
) -> CompileInputs:
    return CompileInputs.capture(
        lean=lean,
        flags=("-DwarningAsError=true", *flags),
        source_files=(
            ("Imported.lean", root / "Imported.lean"),
            ("Foundation.lean", root / "Foundation.lean"),
        ),
        active_inputs=(("ActiveAuthoring.lean", root / "ActiveAuthoring.lean"),),
        dependencies=(),
        toolchain_files=(("lean-toolchain", root / "lean-toolchain"),),
        outputs=outputs,
    )


def _run(lean: Path, source: Path, output: Path) -> None:
    subprocess.run(
        [lean, "-DwarningAsError=true", "-o", output / "Imported.olean", source / "Imported.lean"],
        cwd=source,
        check=True,
        capture_output=True,
        text=True,
    )
    subprocess.run(
        [lean, "-DwarningAsError=true", "-o", output / "Foundation.olean", source / "Foundation.lean"],
        cwd=source,
        env={**os.environ, "LEAN_PATH": str(output)},
        check=True,
        capture_output=True,
        text=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", type=Path, required=True)
    args = parser.parse_args()
    lean = args.lean.resolve(strict=True)

    with TemporaryDirectory(prefix="compiled-import-cache-checks-") as temporary:
        root = Path(temporary)
        source = root / "source"
        source.mkdir()
        (source / "Imported.lean").write_text("def imported : Nat := 7\n", encoding="utf-8")
        (source / "Foundation.lean").write_text("import Imported\ndef foundation : Nat := imported\n", encoding="utf-8")
        (source / "ActiveAuthoring.lean").write_text("def active : Nat := 1\n", encoding="utf-8")
        (source / "lean-toolchain").write_text("pinned-test-toolchain\n", encoding="utf-8")

        cache = CompiledImportCache(root / "cache")
        inputs = _inputs(lean, source)
        cold_destination, hot_destination = root / "cold", root / "hot"
        compilations = 0

        def compile_foundation(output: Path) -> None:
            nonlocal compilations
            compilations += 1
            _run(lean, source, output)

        cold = cache.compile_or_restore(inputs, cold_destination, compile_foundation)
        hot = cache.compile_or_restore(inputs, hot_destination, compile_foundation)
        assert not cold.hit and hot.hit and compilations == 1
        assert cold.compile_seconds >= 0 and hot.compile_seconds == 0
        assert cold.restore_seconds >= 0 and hot.restore_seconds >= 0
        assert (cold_destination / "Foundation.olean").read_bytes() == (hot_destination / "Foundation.olean").read_bytes()

        client = root / "client"
        client.mkdir()
        (client / "Client.lean").write_text("import Foundation\n#check foundation\n", encoding="utf-8")
        subprocess.run(
            [lean, "-DwarningAsError=true", "Client.lean"],
            cwd=client,
            env={**os.environ, "LEAN_PATH": str(hot_destination)},
            check=True,
            capture_output=True,
            text=True,
        )

        assert inputs.key != _inputs(lean, source, flags=("-Dpp.universes=true",)).key
        (source / "Imported.lean").write_text("def imported : Nat := 8\n", encoding="utf-8")
        assert inputs.key != _inputs(lean, source).key
        (source / "Imported.lean").write_text("def imported : Nat := 7\n", encoding="utf-8")
        assert inputs.key != _inputs(lean, source, outputs=("Foundation.ilean",)).key
        (source / "ActiveAuthoring.lean").write_text("def active : Nat := 2\n", encoding="utf-8")
        assert inputs.key != _inputs(lean, source).key
        (source / "ActiveAuthoring.lean").write_text("def active : Nat := 1\n", encoding="utf-8")

        cached_output = cache.root / inputs.key / "artifacts" / "Foundation.olean"
        cached_output.chmod(0o600)
        cached_output.write_bytes(b"corrupt")
        try:
            cache.compile_or_restore(inputs, root / "corrupt-destination", compile_foundation)
        except CacheCorruptionError:
            pass
        else:
            raise AssertionError("Accepted a corrupt matching compiler artifact")
        assert compilations == 1

        print(
            "PASS compiled import cache: "
            f"cold_compile_seconds={cold.compile_seconds:.6f} "
            f"hot_restore_seconds={hot.restore_seconds:.6f}"
        )


if __name__ == "__main__":
    main()
