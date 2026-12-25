"""Content-addressed cache for explicitly approved, compiled Lean imports.

This module deliberately does not decide that a Lean source is safe to cache.
Its caller must enumerate only compilation-only foundational imports and every
file that can affect their elaboration.  It never caches a checking verdict,
stdout, stderr, or an invocation that has not successfully produced the exact
listed compiler artifacts.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import stat
import subprocess
import tempfile
import time
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

_FORMAT = 1
_METADATA = "metadata.json"
_ARTIFACTS = "artifacts"


class CacheCorruptionError(RuntimeError):
    """A matching cache entry is incomplete, modified, or structurally invalid."""


@dataclass(frozen=True)
class FileDigest:
    """A logical path and the digest of its regular-file contents."""

    path: str
    sha256: str


@dataclass(frozen=True)
class CompileInputs:
    """All inputs that may affect a reusable compilation artifact.

    ``source_files`` must contain the compiled module sources.  ``active_inputs``
    contains the active authored inputs from which those sources were derived.
    ``dependencies`` contains every transitive import/package artifact consulted
    through ``LEAN_PATH``.  ``toolchain_files`` must include every selected
    toolchain file other than the Lean executable itself (for example, a pinned
    toolchain manifest or package configuration).

    The caller must pass the exact argument strings used for compilation in
    ``flags`` and the complete expected output layout in ``outputs``.  This
    helper intentionally provides no source-side-effect heuristic: callers must
    establish compilation-only semantics before constructing this object.
    """

    executable: FileDigest
    lean_version: str
    flags: tuple[str, ...]
    source_files: tuple[FileDigest, ...]
    active_inputs: tuple[FileDigest, ...]
    dependencies: tuple[FileDigest, ...]
    toolchain_files: tuple[FileDigest, ...]
    outputs: tuple[str, ...]

    @classmethod
    def capture(
        cls,
        *,
        lean: Path,
        flags: Iterable[str],
        source_files: Iterable[tuple[str, Path]],
        active_inputs: Iterable[tuple[str, Path]],
        dependencies: Iterable[tuple[str, Path]],
        toolchain_files: Iterable[tuple[str, Path]],
        outputs: Iterable[str],
    ) -> CompileInputs:
        lean = lean.resolve(strict=True)
        if not lean.is_file() or lean.is_symlink():
            raise ValueError("Lean executable must be a non-symlink regular file")
        version = subprocess.check_output([lean, "--version"], text=True).strip()
        return cls(
            executable=_digest_file("lean", lean),
            lean_version=version,
            flags=tuple(flags),
            source_files=_capture_files(source_files, "source_files"),
            active_inputs=_capture_files(active_inputs, "active_inputs"),
            dependencies=_capture_files(dependencies, "dependencies"),
            toolchain_files=_capture_files(toolchain_files, "toolchain_files"),
            outputs=_paths(outputs, "outputs"),
        ).validated()

    def validated(self) -> CompileInputs:
        if not self.lean_version or not self.source_files or not self.active_inputs:
            raise ValueError("Lean version, sources, and active inputs are required")
        if not self.toolchain_files:
            raise ValueError("At least one pinned toolchain file is required")
        for group in (
            self.source_files,
            self.active_inputs,
            self.dependencies,
            self.toolchain_files,
        ):
            if len({item.path for item in group}) != len(group):
                raise ValueError("Each input group must have distinct logical paths")
            for item in group:
                _logical_path(item.path)
                if len(item.sha256) != 64 or any(c not in "0123456789abcdef" for c in item.sha256):
                    raise ValueError("Input digest must be a lowercase SHA-256")
        if not self.outputs:
            raise ValueError("At least one compiled output is required")
        return self

    def manifest(self) -> dict[str, object]:
        self.validated()
        return {
            "format": _FORMAT,
            "executable": self.executable.__dict__,
            "lean_version": self.lean_version,
            "flags": list(self.flags),
            "source_files": [item.__dict__ for item in self.source_files],
            "active_inputs": [item.__dict__ for item in self.active_inputs],
            "dependencies": [item.__dict__ for item in self.dependencies],
            "toolchain_files": [item.__dict__ for item in self.toolchain_files],
            "outputs": list(self.outputs),
        }

    @property
    def key(self) -> str:
        return _sha256(_canonical_json(self.manifest()).encode())


@dataclass(frozen=True)
class CacheUse:
    """Timing evidence for an artifact restore or a normal first compilation."""

    hit: bool
    lookup_seconds: float
    compile_seconds: float
    restore_seconds: float


class CompiledImportCache:
    """Read/write immutable entries rooted below a caller-owned cache directory.

    Integration API:

    1. Prove a narrowly scoped module is compilation-only outside this helper.
    2. Capture every effective input with :meth:`CompileInputs.capture`.
    3. Call :meth:`compile_or_restore` with a callback that compiles only those
       modules into the supplied empty directory and returns successfully only
       after Lean itself succeeds.
    4. Run all normal verification commands afterwards, regardless of cache hit.

    A cache miss invokes the callback.  A matching but malformed or changed
    entry raises :class:`CacheCorruptionError`; it is never silently rebuilt.
    """

    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(mode=0o700, parents=True, exist_ok=True)
        if not self.root.is_dir() or self.root.is_symlink():
            raise ValueError("Cache root must be a non-symlink directory")

    def compile_or_restore(
        self,
        inputs: CompileInputs,
        destination: Path,
        compile_artifacts: Callable[[Path], None],
    ) -> CacheUse:
        """Restore ``inputs.outputs`` or compile them into a private staging area.

        ``compile_artifacts`` receives an empty directory and must create exactly
        the relative files listed in ``inputs.outputs``.  Its return value is not
        interpreted, which prevents this cache from retaining an executable
        verdict.  Exceptions leave no cache entry.
        """
        began = time.perf_counter()
        entry = self._matching_entry(inputs)
        lookup_seconds = time.perf_counter() - began
        if entry is not None:
            restore_began = time.perf_counter()
            self._restore(entry, inputs, destination)
            return CacheUse(True, lookup_seconds, 0.0, time.perf_counter() - restore_began)

        with tempfile.TemporaryDirectory(prefix="compile-import-", dir=self.root) as work:
            artifacts = Path(work) / "outputs"
            artifacts.mkdir()
            compile_began = time.perf_counter()
            compile_artifacts(artifacts)
            compile_seconds = time.perf_counter() - compile_began
            self._store(inputs, artifacts)
        restore_began = time.perf_counter()
        entry = self._matching_entry(inputs)
        if entry is None:  # pragma: no cover - defensive; _store must publish it.
            raise CacheCorruptionError("cache entry disappeared after publication")
        self._restore(entry, inputs, destination)
        return CacheUse(False, lookup_seconds, compile_seconds, time.perf_counter() - restore_began)

    def _matching_entry(self, inputs: CompileInputs) -> Path | None:
        entry = self.root / inputs.key
        if not entry.exists():
            return None
        if not entry.is_dir() or entry.is_symlink():
            raise CacheCorruptionError(f"cache entry is not an immutable directory: {entry}")
        self._validate_entry(entry, inputs)
        return entry

    def _store(self, inputs: CompileInputs, artifacts: Path) -> None:
        files = _artifact_files(artifacts, inputs.outputs)
        entry = self.root / inputs.key
        staged = Path(tempfile.mkdtemp(prefix=f".{inputs.key}.", dir=self.root))
        try:
            artifact_root = staged / _ARTIFACTS
            artifact_root.mkdir()
            artifact_manifest = []
            for relative, source in files:
                target = artifact_root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)
                artifact_manifest.append({"path": relative, "sha256": _hash_path(target)})
            metadata = {"inputs": inputs.manifest(), "artifacts": artifact_manifest}
            (staged / _METADATA).write_text(_canonical_json(metadata) + "\n", encoding="utf-8")
            _make_read_only(staged)
            try:
                os.replace(staged, entry)
            except FileExistsError:
                self._validate_entry(entry, inputs)
        finally:
            if staged.exists():
                _make_writable(staged)
                shutil.rmtree(staged)

    def _validate_entry(self, entry: Path, inputs: CompileInputs) -> None:
        metadata_path = entry / _METADATA
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            raise CacheCorruptionError(f"cache metadata is unreadable: {entry}") from error
        if not isinstance(metadata, dict) or metadata.get("inputs") != inputs.manifest():
            raise CacheCorruptionError(f"cache key has mismatched input manifest: {entry}")
        artifacts = metadata.get("artifacts")
        if not isinstance(artifacts, list) or [item.get("path") for item in artifacts if isinstance(item, dict)] != list(inputs.outputs):
            raise CacheCorruptionError(f"cache artifact manifest is invalid: {entry}")
        for item in artifacts:
            if not isinstance(item, dict) or set(item) != {"path", "sha256"}:
                raise CacheCorruptionError(f"cache artifact metadata is invalid: {entry}")
            path = entry / _ARTIFACTS / _logical_path(item["path"])
            if path.is_symlink() or not path.is_file() or _hash_path(path) != item["sha256"]:
                raise CacheCorruptionError(f"cache artifact is corrupt: {path}")

    def _restore(self, entry: Path, inputs: CompileInputs, destination: Path) -> None:
        targets = [(relative, destination / relative) for relative in inputs.outputs]
        if any(path.exists() or path.is_symlink() for _, path in targets):
            raise FileExistsError("Refusing to overwrite compiler output during cache restore")
        for relative, target in targets:
            source = entry / _ARTIFACTS / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            temporary = target.with_name(f".{target.name}.cache-tmp")
            try:
                shutil.copyfile(source, temporary)
                os.replace(temporary, target)
            finally:
                temporary.unlink(missing_ok=True)


def _capture_files(files: Iterable[tuple[str, Path]], name: str) -> tuple[FileDigest, ...]:
    captured = tuple(_digest_file(relative, Path(path)) for relative, path in files)
    if len({item.path for item in captured}) != len(captured):
        raise ValueError(f"{name} has duplicate logical paths")
    return captured


def _digest_file(relative: str, path: Path) -> FileDigest:
    _logical_path(relative)
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a non-symlink regular file: {path}")
    return FileDigest(relative, _hash_path(path))


def _paths(paths: Iterable[str], name: str) -> tuple[str, ...]:
    result = tuple(str(_logical_path(path)) for path in paths)
    if len(set(result)) != len(result):
        raise ValueError(f"{name} has duplicate paths")
    return result


def _logical_path(value: str) -> str:
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts or str(path) in {".", ""}:
        raise ValueError(f"Expected a safe relative POSIX path: {value!r}")
    return path.as_posix()


def _artifact_files(root: Path, outputs: tuple[str, ...]) -> list[tuple[str, Path]]:
    files = []
    for relative in outputs:
        source = root / relative
        if source.is_symlink() or not source.is_file():
            raise CacheCorruptionError(f"compiler did not produce expected artifact: {relative}")
        files.append((relative, source))
    produced = sorted(
        path.relative_to(root).as_posix()
        for path in root.rglob("*")
        if path.is_file() or path.is_symlink()
    )
    if produced != sorted(outputs):
        raise CacheCorruptionError("compiler produced artifacts outside the declared output layout")
    return files


def _hash_path(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _sha256(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _canonical_json(value: object) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _make_read_only(root: Path) -> None:
    for path in sorted(root.rglob("*"), reverse=True):
        path.chmod(0o555 if path.is_dir() else 0o444)
    root.chmod(0o555)


def _make_writable(root: Path) -> None:
    for path in sorted(root.rglob("*")):
        path.chmod(stat.S_IRWXU)
    root.chmod(stat.S_IRWXU)
