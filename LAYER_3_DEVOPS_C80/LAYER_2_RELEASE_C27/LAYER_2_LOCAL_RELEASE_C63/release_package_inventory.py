"""Collect and validate Local Release package source files."""

from pathlib import Path
import re
import stat

from LAYER_1_RUNTIME_IMAGES_C81.LAYER_1_RUNTIME_IMAGES_C81__shared import (
    _LAYER_NAMES,
    RETIRED_ASSETS,
    LocalReleaseError,
    _ignored,
    _project_path,
    _walk_regular_files,
)

_DEFAULT_PRODUCT = "LAYER_1_FRAMEWORK_METHODOLOGY"
_ROOT_PACKAGE_EXCLUDES = frozenset(
    {
        ".anechoic_install",
        *map(str.casefold, (_DEFAULT_PRODUCT, *_LAYER_NAMES)),
    }
)
_ROOT_PROJECT_GOAL = re.compile(r"[A-Z]+-S-[0-9]+-SPEC-PROJECT_GOAL--.+\.md")


def _walk_package_tree(root, source, product, excluded, tracked):
    if tracked is not None and source != product:
        return _tracked_package_tree(root, source, excluded, tracked)
    return _walk_regular_files(
        source,
        excluded_directories=excluded,
        excluded_root_prefix=(".anechoic_", "_anechoic_")
        if source == root
        else (),
        excluded_root_directories=_ROOT_PACKAGE_EXCLUDES
        if source == root
        else frozenset(),
        excluded_root_files=frozenset({".git"})
        if source == root
        else frozenset(),
    )


def _tracked_package_tree(root, source, excluded, tracked):
    prefix = source.relative_to(root)
    result = []
    for relative in sorted(tracked):
        if not relative.is_relative_to(prefix):
            continue
        parts = relative.relative_to(prefix).parts
        if not parts or any(_ignored(part) for part in parts):
            continue
        parents = tuple(part.casefold() for part in parts[:-1])
        if set(parents) & excluded:
            continue
        if source == root and (
            parts == (".git",)
            or (
                parents
                and (
                    parents[0] in _ROOT_PACKAGE_EXCLUDES
                    or parents[0].startswith((".anechoic_", "_anechoic_"))
                )
            )
        ):
            continue
        path = _project_path(
            root, relative, label="package-source", require_exists=True
        )
        if not stat.S_ISREG(path.lstat().st_mode):
            raise LocalReleaseError("local-release-package-source-unavailable")
        result.append(path)
    return result


def _package_sources(root, product, package, excluded, manifest_path, tracked):
    trees = (
        (root, Path(".")),
        (product, Path(".")),
        (
            root
            / "LAYER_4_ENGINE_STUDIO_C14/FEATURE_AGENTIC/FEATURE_SKILLS/ane",
            Path("SKILLS/ane"),
        ),
    )
    sources: list[tuple[Path, Path]] = []
    inventories: list[tuple[Path, list[Path]]] = []
    for source, destination in trees:
        if source.is_symlink() or not source.is_dir():
            raise LocalReleaseError("local-release-package-source-unavailable")
        members = _walk_package_tree(root, source, product, excluded, tracked)
        if not members:
            raise LocalReleaseError("local-release-package-source-unavailable")
        inventories.append((source, members))
        (package / destination).mkdir(parents=True, exist_ok=True)
        sources.extend(
            (entry, destination / entry.relative_to(source))
            for entry in members
            if entry != manifest_path
            and not (
                entry.parent == root
                and _ROOT_PROJECT_GOAL.fullmatch(entry.name)
            )
            and (destination / entry.relative_to(source)).as_posix()
            not in RETIRED_ASSETS
        )
    return sources, inventories
