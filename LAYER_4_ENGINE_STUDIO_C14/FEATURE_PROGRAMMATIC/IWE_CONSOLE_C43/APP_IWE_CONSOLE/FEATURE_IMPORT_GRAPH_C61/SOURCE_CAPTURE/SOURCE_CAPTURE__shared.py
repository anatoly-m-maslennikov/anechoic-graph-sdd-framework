"""Select source files and extract imports without execution."""

from __future__ import annotations

from contextlib import suppress
from hashlib import sha256
import os
import stat
import sys
from pathlib import Path, PurePosixPath
from typing import Iterable, Mapping

from dulwich.errors import NotGitRepository
from dulwich.ignore import (
    IgnoreFilter,
    IgnoreFilterManager,
    default_user_ignore_filter_path,
)
from dulwich.repo import Repo

from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    NATIVE_DEPENDENCY_LANGUAGES,
    _file_language,
    _suffix_language,
    ImportSite as ImportSite,
    Source as Source,
)
from .source_parser import _parse
from .source_parser import _Imports as _Imports
from FEATURE_PROGRAMMATIC.realization_contracts.realization_sources__shared import (
    excluded_source_path as excluded_source_path,
)


_RESOLUTION_INPUTS = frozenset(
    {
        ".gitignore",
        "Cargo.toml",
        "go.mod",
        "pyproject.toml",
        "uv.lock",
        "package.json",
        "tsconfig.json",
    }
)
_RUST_CAPTURE = "ANECHOIC_C61_CAPTURE_BIN"


def _rust_binary() -> Path | None:
    if not (binary := os.getenv(_RUST_CAPTURE)):
        return None
    if sys.version_info[:2] != (3, 14):
        raise ValueError("C61 Rust source capture requires Python 3.14")
    path = Path(binary)
    if (
        not path.is_absolute()
        or not path.is_file()
        or not os.access(path, os.X_OK)
    ):
        raise ValueError(
            "C61 Rust source capture requires an absolute executable"
        )
    return path


def _root_path(root: Path) -> Path:
    path = Path(root).resolve()
    if not path.is_dir():
        raise ValueError(f"Project root is not a directory: {root}")
    return path


def _relative(value: str | None) -> str | None:
    if not isinstance(value, str):
        return None
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts:
        return None
    result = path.as_posix()
    return None if result == "." else result


def _relative_path(root: Path, path: Path) -> str | None:
    try:
        return PurePosixPath(path.relative_to(root).as_posix()).as_posix()
    except ValueError:
        return None


def _has_symlink_ancestor(root: Path, path: Path) -> bool:
    current = path
    while current != root:
        if current.is_symlink():
            return True
        current = current.parent
    return root.is_symlink()


def _iter_files(
    root: Path, *, source_only: bool = True, observe_directory=None
) -> Iterable[Path]:
    pending = [root]
    while pending:
        directory = pending.pop()
        if observe_directory is not None:
            observe_directory(directory)
        try:
            entries = sorted(
                os.scandir(directory),
                key=lambda entry: entry.name,
                reverse=True,
            )
        except FileNotFoundError:
            continue
        for entry in entries:
            if entry.is_symlink():
                continue
            path = Path(entry.path)
            is_directory = entry.is_dir(follow_symlinks=False)
            if entry.name == ".git" or (
                source_only
                and excluded_source_path(
                    path.relative_to(root).as_posix(), directory=is_directory
                )
            ):
                continue
            if is_directory:
                pending.append(path)
            elif entry.is_file(follow_symlinks=False):
                yield path


def _git_ignored(root: Path, relatives: Iterable[str]) -> set[str]:
    values = tuple(sorted(set(relatives)))
    if not values:
        return set()
    try:
        repo = Repo.discover(root, across_filesystem=False)
    except OSError, NotGitRepository:
        return set()
    with repo:
        root_relative = root.relative_to(Path(repo.path).resolve())
        config = repo.get_config_stack()
        filters = []
        for path in (
            default_user_ignore_filter_path(config),
            os.path.join(repo.commondir(), "info", "exclude"),
        ):
            with suppress(OSError):
                filters.append(
                    IgnoreFilter.from_path(os.path.expanduser(path))
                )
        manager = IgnoreFilterManager(
            repo.path,
            filters,
            config.get_boolean((b"core",), b"ignorecase", False),
        )
        index = repo.open_index()
        return {
            relative
            for relative in values
            if (name := (root_relative / PurePosixPath(relative)).as_posix())
            and os.fsencode(name) not in index
            and manager.is_ignored(name)
        }


def _input_files(
    root: Path, changed: set[str] | None, observe=None
) -> Iterable[Path]:
    if changed is None:
        yield from _iter_files(root, observe_directory=observe)
        return
    for relative in changed:
        if excluded_source_path(relative):
            continue
        if observe is not None:
            observe((root / relative).parent)
        path = _event_path(root, relative)
        if path is None:
            continue
        try:
            mode = path.stat().st_mode
        except FileNotFoundError:
            continue
        if stat.S_ISDIR(mode):
            if not excluded_source_path(relative, directory=True):
                yield from _iter_files(path, observe_directory=observe)
        elif stat.S_ISREG(mode):
            yield path


def _discover(
    root: Path,
    include: tuple[str, ...],
    changed: set[str] | None,
    *,
    observe=None,
) -> list[tuple[str, Path, str]]:
    candidates: dict[str, tuple[Path, str]] = {}
    for path in _input_files(root, changed, observe):
        if observe is not None and path.name in _RESOLUTION_INPUTS:
            observe(path)
        relative = _relative_path(root, path)
        language = _file_language(path)
        if relative is not None and language is not None:
            candidates[relative] = (path, language)

    explicit = set(map(_relative, include))
    ignored = _git_ignored(root, candidates.keys() - explicit)
    return [
        (relative, path, language)
        for relative, (path, language) in sorted(candidates.items())
        if relative not in ignored
    ]


def _stat_signature(path: Path) -> str:
    try:
        stat = path.lstat()
        value = ":".join(
            str(getattr(stat, field))
            for field in (
                "st_dev",
                "st_ino",
                "st_mode",
                "st_size",
                "st_mtime_ns",
                "st_ctime_ns",
            )
        )
    except OSError:
        value = f"missing:{path}"
    return f"stat:{sha256(value.encode()).hexdigest()}"


def _scan(
    relative: str,
    path: Path,
    language: str,
    previous: Source | None,
    hashes: dict[str, str] | None = None,
) -> Source:
    signature = _stat_signature(path)
    if (
        previous is not None
        and previous.status != "read_error"
        and previous.language == language
        and previous.signature == signature
        and (
            language not in NATIVE_DEPENDENCY_LANGUAGES
            or previous.status == "unsupported"
        )
    ):
        return previous
    try:
        if language == "python":
            data = path.read_bytes()
        else:
            with path.open("rb") as handle:
                data = handle.read(1)
    except OSError as error:
        print(
            f"import graph: {relative}: read error: {error}", file=sys.stderr
        )
        return Source(
            language, "read_error", signature, error_message=str(error)
        )
    if hashes is not None and language == "python":
        hashes[relative] = sha256(data).hexdigest()
    return _parse(relative, language, data, signature)


def capture(
    root: Path,
    previous: Mapping[str, Source] | None,
    include: tuple[str, ...] = (),
    *,
    changes: list[dict[str, str | None]] | None = None,
    witnesses: dict[Path, str] | None = None,
    evidence: dict | None = None,
) -> dict[str, Source]:
    """Capture selected source, reusing an unchanged file's parsed result."""
    root = _root_path(root)
    prior = previous or {}
    changed = _changed_paths(changes) if changes is not None else None
    if changed and any(
        PurePosixPath(path).name == ".gitignore" for path in changed
    ):
        changed = None
    if changed is not None:
        changed.update(
            path
            for path, source in prior.items()
            if source.status == "read_error"
        )
    if evidence is not None:
        evidence["mode"] = "full" if changed is None else "addressed"
        evidence["coverage"]["complete"] = (
            ["."] if changed is None else sorted(changed)
        )
    retained = (
        {}
        if changed is None
        else {
            path: source
            for path, source in prior.items()
            if not any(
                path == item or path.startswith(item + "/") for item in changed
            )
        }
    )

    def observe(path):
        if path not in witnesses:
            witnesses[path] = _stat_signature(path)

    try:
        discovered = _discover(
            root,
            include,
            changed,
            observe=None if witnesses is None else observe,
        )
    except OSError as error:
        if evidence is not None:
            path = (
                _relative_path(root, Path(error.filename))
                if error.filename
                else "."
            )
            path = path or "."
            evidence["coverage"]["complete"] = []
            evidence["coverage"]["incomplete"].append(path)
            evidence["failures"].append(
                {
                    "path": path,
                    "stage": "discovery",
                    "code": "discovery_error",
                    "diagnostic": str(error),
                }
            )
        raise
    if binary := _rust_binary():
        from ..rust_source_capture import capture_sources

        staged = capture_sources(
            binary,
            root,
            discovered,
            prior,
            _stat_signature,
            None if evidence is None else evidence["hashes"],
        )
    else:
        staged = {}
    retained.update(
        {
            relative: (
                staged[relative]
                if relative in staged
                else _scan(
                    relative,
                    path,
                    language,
                    prior.get(relative),
                    None if evidence is None else evidence["hashes"],
                )
            )
            for relative, path, language in discovered
        }
    )
    from .web_imports import capture_web

    capture_web(
        root, retained, hashes=None if evidence is None else evidence["hashes"]
    )
    if evidence is not None:
        _capture_evidence(evidence, retained, prior)
    return retained


def _capture_evidence(evidence, retained, prior):
    for path, source in retained.items():
        if source.status in ("read_error", "parse_error"):
            stage = "read" if source.status == "read_error" else "parse"
            evidence["failures"].append(
                {
                    "path": path,
                    "stage": stage,
                    "code": source.status,
                    "diagnostic": source.error_message or source.status,
                }
            )
            if stage == "read":
                evidence["coverage"]["incomplete"].append(path)
    evidence["actions"] = {
        "replaced": sorted(
            path
            for path, source in retained.items()
            if source is not prior.get(path)
        ),
        "reused": sorted(
            path
            for path, source in retained.items()
            if source is prior.get(path)
        ),
        "removed": sorted(prior.keys() - retained.keys()),
    }


def _changed_paths(changes: list[dict[str, str | None]]) -> set[str]:
    return {
        relative
        for change in changes
        for key in ("old_path", "new_path")
        if (relative := _relative(change.get(key))) is not None
    }


def _directory_has_source(directory: Path) -> bool:
    return any(
        _file_language(path) is not None for path in _iter_files(directory)
    )


def _touches_previous(relative: str, previous: Mapping[str, Source]) -> bool:
    return relative in previous or any(
        item.startswith(relative + "/") for item in previous
    )


def _event_path(root: Path, relative: str) -> Path | None:
    path = root.joinpath(*PurePosixPath(relative).parts)
    if _has_symlink_ancestor(root, path):
        return None
    return path if path.resolve(strict=False).is_relative_to(root) else None


def _path_relevant(
    root: Path, relative: str, previous: Mapping[str, Source]
) -> bool:
    if excluded_source_path(relative):
        return False
    if _touches_previous(relative, previous):
        return True
    path = _event_path(root, relative)
    if path is None:
        return False
    name = PurePosixPath(relative).name
    if name in _RESOLUTION_INPUTS or name.casefold() in _RESOLUTION_INPUTS:
        return True
    if path.is_dir():
        return not excluded_source_path(
            relative, directory=True
        ) and _directory_has_source(path)
    return (
        _suffix_language(path) is not None or _file_language(path) is not None
    )


def relevant_change(
    root: Path,
    changes: list[dict[str, str | None]],
    previous: Mapping[str, Source] | None,
) -> bool:
    """Return whether a watcher batch can affect inventory or resolution."""
    root = Path(root).resolve()
    prior = previous or {}
    return any(
        _path_relevant(root, path, prior) for path in _changed_paths(changes)
    )


__all__ = [
    "ImportSite",
    "Source",
    "capture",
    "excluded_source_path",
    "relevant_change",
]
