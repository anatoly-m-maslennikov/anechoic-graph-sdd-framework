"""Enforce explicit, locked Python launches and refuse uv shebangs."""

from pathlib import Path
import re
import subprocess
import sys

import yaml

from ..source_inventory.source_inventory__shared import repository_paths
from . import python_bytecode
from ._python_launch_args import PYTHON, _command_environment

_UV = {"uv", "uv.exe"}
_UV_VALUE_OPTIONS = {
    "--config-file",
    "--cache-dir",
    "--default-index",
    "--directory",
    "--env-file",
    "--extra",
    "--extra-index-url",
    "--find-links",
    "--group",
    "--index",
    "--index-url",
    "--no-extra",
    "--no-group",
    "--only-group",
    "--package",
    "--python",
    "--python-platform",
    "--with",
    "--with-editable",
    "--with-requirements",
    "-f",
    "-i",
    "-p",
    "-w",
}
_UV_SHEBANG = re.compile(
    rb"""(?:[ \t/="'-]|^#!)uv(?:\.exe)?(?:['" \t\r\n]|$)"""
)


def _python_target(command):
    return PYTHON.fullmatch(command) or command.endswith((".py", ".pyw"))


def _uv_without_environment(arguments):
    remaining = iter(arguments)
    project = locked = bypass = False
    for argument in remaining:
        if argument == "--project":
            value = next(remaining, "")
            project = bool(value) and not value.startswith("-")
        elif argument.startswith("--project="):
            project = bool(argument.split("=", 1)[1])
        elif argument == "--locked":
            locked = True
        elif argument in {"--active", "--no-project"}:
            bypass = True
        elif argument in _UV_VALUE_OPTIONS:
            next(remaining, None)
        elif argument in {"-m", "--module", "-s", "--script"}:
            return True
        elif argument == "--" or not argument.startswith("-"):
            target = next(remaining, "") if argument == "--" else argument
            return bool(
                _python_target(target)
                and (
                    not PYTHON.fullmatch(target)
                    or not (project and locked)
                    or bypass
                )
            )
    return False


def _unscoped_python(tokens):
    command, _ = _command_environment(tokens)
    if not command:
        return False
    if Path(command[0]).name in _UV and command[1:2] == ["run"]:
        return _uv_without_environment(command[2:])
    return bool(_python_target(command[0]))


def _uv_shebangs(root):
    for relative in sorted(repository_paths(root, (".",))):
        if relative.suffix and relative.suffix not in {
            ".py",
            ".pyw",
            ".sh",
            ".bash",
        }:
            continue
        path = root / relative
        if path.is_symlink() or not path.is_file():
            continue
        with path.open("rb") as source:
            line = source.readline(4096)
        if line.startswith(b"#!") and _UV_SHEBANG.search(line):
            yield f"{relative}:1: uv shebang is forbidden"


def check(root: Path) -> int:
    try:
        shebangs = list(_uv_shebangs(root))
        launches = python_bytecode.findings(
            root,
            violates=_unscoped_python,
            message="Python launch requires uv run --project <environment> --locked python",
            include_root_launchers=True,
        )
    except (
        OSError,
        ValueError,
        SyntaxError,
        subprocess.SubprocessError,
        yaml.YAMLError,
    ) as error:
        print(f"Static Python launch check failed: {error}", file=sys.stderr)
        return 1
    shebang_locations = {
        finding.split(": uv shebang", 1)[0] for finding in shebangs
    }
    violations = shebangs + [
        finding
        for finding in launches
        if finding.split(": Python launch", 1)[0] not in shebang_locations
    ]
    print(
        f"Static check: Python launches: {len(violations)} findings",
        flush=True,
    )
    if violations:
        print("\n".join(violations), file=sys.stderr)
    return int(bool(violations))
