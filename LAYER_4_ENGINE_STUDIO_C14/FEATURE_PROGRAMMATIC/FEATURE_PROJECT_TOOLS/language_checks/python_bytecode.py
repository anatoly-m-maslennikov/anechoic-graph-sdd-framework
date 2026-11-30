"""Find statically visible Python launches without bytecode containment."""

import os
from pathlib import Path
import subprocess
import sys
import tokenize

import yaml

from FEATURE_PROGRAMMATIC.FEATURE_PROJECT_TOOLS.source_inventory.source_inventory__shared import (
    CODE_ROOTS,
    GENERATED_STATE_DIRECTORIES,
    repository_paths,
)

from ._python_launch_args import safe_prefix as safe_prefix
from ._python_launch_args import unsafe as unsafe
from ._python_launch_sources import (
    python_findings as python_findings,
    shell_findings as shell_findings,
    yaml_findings as yaml_findings,
)


def paths(root, *, include_root_launchers=False):
    roots = (
        *CODE_ROOTS,
        ".github",
        ":(top,glob)*.md",
        ":(top,glob)*.sh",
        ":(top,glob)*.py",
    )
    if include_root_launchers:
        roots += (":(top,glob)*",)
    return sorted(repository_paths(root, roots))


def _source_lines(path, violates, include_launchers, build_check):
    suffix = path.suffix
    if suffix in {".py", ".pyw"}:
        with tokenize.open(path) as file:
            source = file.read()
        lines = python_findings(source, violates=violates)
        if source.startswith("#!"):
            lines.extend(
                shell_findings(
                    source.splitlines()[0] + " __script__",
                    violates=violates,
                )
            )
        return lines
    if suffix in {".yml", ".yaml"}:
        return yaml_findings(
            path.read_text(encoding="utf-8"), violates=violates
        )
    docker = path.name == "Dockerfile"
    if not docker and suffix not in {".sh", ".bash", ".md"}:
        if suffix or not include_launchers:
            return []
        with path.open("rb") as file:
            if file.read(2) != b"#!":
                return []
    return shell_findings(
        path.read_text(encoding="utf-8"),
        suffix == ".md",
        docker,
        violates=violates,
        build_check=build_check,
    )


def findings(
    root,
    *,
    violates=unsafe,
    message="Python launch may write bytecode outside .anechoic_tmp",
    include_root_launchers=False,
    path_check=None,
    build_check=None,
):
    result = []
    for relative in paths(root, include_root_launchers=include_root_launchers):
        if any(
            part.lower()
            in {
                "archive",
                "archives",
                "archived",
                "node_modules",
                "dist",
                "build",
            }
            for part in relative.parts
        ):
            continue
        path = root / relative
        if not path.is_file() or path.is_symlink():
            continue
        check = violates if path_check is None else path_check(relative)
        lines = _source_lines(path, check, include_root_launchers, build_check)
        result.extend(
            f"{relative}:{line}: {message}" for line in sorted(set(lines))
        )
    return result


def cache_findings(root):
    excluded = {".git", "node_modules", *GENERATED_STATE_DIRECTORIES}
    for directory, children, _ in os.walk(root):
        parent = Path(directory)
        if "__pycache__" in children:
            children.remove("__pycache__")
            relative = (parent / "__pycache__").relative_to(root)
            yield f"{relative}: bytecode cache outside .anechoic_tmp"
        children[:] = [name for name in children if name not in excluded]


def check(root: Path) -> int:
    try:
        print("Static check: Python bytecode", flush=True)
        violations = [*findings(root), *sorted(cache_findings(root))]
    except (
        OSError,
        ValueError,
        SyntaxError,
        subprocess.SubprocessError,
        yaml.YAMLError,
    ) as error:
        print(f"Static Python bytecode check failed: {error}", file=sys.stderr)
        return 1
    if violations:
        print("\n".join(violations), file=sys.stderr)
        print(f"{len(violations)} Python bytecode violations", file=sys.stderr)
    return int(bool(violations))
