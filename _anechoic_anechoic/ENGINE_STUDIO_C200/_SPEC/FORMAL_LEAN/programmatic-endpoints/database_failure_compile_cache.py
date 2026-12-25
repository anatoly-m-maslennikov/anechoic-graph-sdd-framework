"""Narrow cache adapter for the exact, reviewed ``DatabaseFailure`` source.

This caches only a successful ``DatabaseFailure.olean`` compilation.  It never
caches a check or verifier verdict.  Any source or toolchain expansion fails
closed rather than broadening the cache's scope.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import platform
import subprocess
from pathlib import Path
from typing import Final

from compiled_import_cache import CacheUse, CompiledImportCache, CompileInputs

ROOT: Final = Path(__file__).resolve().parent
SOURCE: Final = ROOT.parent / "programmatic-spec" / "DatabaseFailure.lean"
SOURCE_SHA256: Final = "bc5c0b0f4526c781130a85ae66b94fea536ff16af7fe22762d931b40ec5e3b18"
MODULE: Final = "DatabaseFailure"
OUTPUT: Final = f"{MODULE}.olean"
_EFFECTIVE_ENVIRONMENT: Final = ("LEAN_PATH", "LEAN_SRC_PATH", "LEAN_SYSROOT")


def _sterile_environment() -> dict[str, str]:
    environment = dict(os.environ)
    for name in _EFFECTIVE_ENVIRONMENT:
        environment.pop(name, None)
    return environment


def _require_exact_reviewed_source(source: Path) -> Path:
    """Restrict caching to the single source revision reviewed as pure declarations."""
    source = source.resolve(strict=True)
    if source != SOURCE.resolve(strict=True):
        raise ValueError("DatabaseFailure cache accepts only its reviewed source path")
    with source.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    if actual != SOURCE_SHA256:
        raise ValueError("DatabaseFailure source changed; fresh review is required")
    return source


def _run(lean: Path, *arguments: str | Path) -> str:
    return subprocess.check_output(
        [lean, *arguments], text=True, env=_sterile_environment()
    )


def _compiler_resolved_olean_closure(lean: Path, source: Path, library: Path) -> tuple[Path, ...]:
    """Ask Lean for all resolved imports, then reject anything beyond Init."""
    resolved = {
        Path(path).resolve(strict=True)
        for path in _run(lean, "--deps", source).splitlines()
        if path
    }
    expected = library / "Init.olean"
    if resolved != {expected}:
        raise ValueError(f"Unexpected compiler-resolved .olean closure: {resolved!r}")
    return (expected,)


def _runtime_closure(lean: Path, prefix: Path) -> tuple[Path, ...]:
    """Hash every non-system dylib actually loaded by the pinned Lean executable."""
    if platform.system() != "Darwin":
        raise ValueError("Pinned DatabaseFailure cache currently requires Darwin otool")
    rpaths = (prefix / "lib", prefix / "lib" / "lean")
    pending = [lean]
    visited: set[Path] = set()
    while pending:
        image = pending.pop().resolve(strict=True)
        if image in visited:
            continue
        if image.is_symlink() or not image.is_file() or prefix not in image.parents:
            raise ValueError(f"Unexpected Lean runtime image: {image}")
        visited.add(image)
        lines = _run(Path("otool"), "-L", image).splitlines()[1:]
        for line in lines:
            dependency = line.strip().split(" (", 1)[0]
            if dependency.startswith("/usr/lib/"):
                continue
            if dependency.startswith("@rpath/"):
                candidates = [path / dependency.removeprefix("@rpath/") for path in rpaths]
            else:
                candidates = [Path(dependency)]
            matched = next((path for path in candidates if path.is_file()), None)
            if matched is None:
                raise ValueError(f"Unresolved non-system Lean runtime dependency: {dependency}")
            pending.append(matched)
    return tuple(sorted(visited))


def inputs_for_database_failure(lean: Path, *, source: Path = SOURCE) -> CompileInputs:
    """Capture the exact source, compiler imports, runtime images, and environment."""
    lean = lean.resolve(strict=True)
    source = _require_exact_reviewed_source(source)
    prefix = Path(_run(lean, "--print-prefix").strip()).resolve(strict=True)
    library = Path(_run(lean, "--print-libdir").strip()).resolve(strict=True)
    if lean != prefix / "bin" / "lean" or library != prefix / "lib" / "lean":
        raise ValueError("Pinned Lean layout changed; cache closure needs review")
    olean_closure = _compiler_resolved_olean_closure(lean, source, library)
    runtime_closure = _runtime_closure(lean, prefix)
    source_root = str(source.parent)
    source_argument = str(source)
    files = tuple(
        (path.relative_to(prefix).as_posix(), path)
        for path in (*olean_closure, *runtime_closure)
        if path != lean
    )
    return CompileInputs.capture(
        lean=lean,
        flags=(
            f"--root={source_root}",
            "-o",
            OUTPUT,
            source_argument,
            *[f"{name}=<unset>" for name in _EFFECTIVE_ENVIRONMENT],
            f"host={platform.system()}-{platform.release()}-{platform.machine()}",
        ),
        source_files=(("programmatic-spec/DatabaseFailure.lean", source),),
        active_inputs=(("programmatic-spec/DatabaseFailure.lean", source),),
        dependencies=tuple(
            (path.relative_to(prefix).as_posix(), path) for path in olean_closure
        ),
        toolchain_files=files,
        outputs=(OUTPUT,),
    )


def _compile(lean: Path, artifacts: Path) -> None:
    subprocess.run(
        [
            lean,
            f"--root={SOURCE.parent.resolve(strict=True)}",
            "-o",
            OUTPUT,
            SOURCE.resolve(strict=True),
        ],
        cwd=artifacts,
        env=_sterile_environment(),
        check=True,
    )


def compile_database_failure(
    lean: Path, cache_root: Path, output_directory: Path
) -> CacheUse:
    inputs = inputs_for_database_failure(lean)
    return CompiledImportCache(cache_root).compile_or_restore(
        inputs, output_directory, lambda artifacts: _compile(lean, artifacts)
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = compile_database_failure(args.lean, args.cache, args.output)
    state = "hit" if result.hit else "miss"
    print(
        f"DatabaseFailure compiled-import cache {state}; "
        f"lookup={result.lookup_seconds:.6f}s "
        f"compile={result.compile_seconds:.6f}s "
        f"restore={result.restore_seconds:.6f}s"
    )


if __name__ == "__main__":
    main()
