"""Check the repository Rust build storage configuration."""

from pathlib import Path
from subprocess import SubprocessError
import sys
import tomllib

from . import source_inventory__shared as sources

_TARGET = ".anechoic_build/rust/target"
_ENV = {"CARGO_TARGET_DIR", "CARGO_BUILD_TARGET_DIR", "CARGO_BUILD_BUILD_DIR"}


def _config(path: Path) -> dict:
    with path.open("rb") as stream:
        return tomllib.load(stream)


def _overrides(config: dict) -> bool:
    build = config.get("build", {})
    env = config.get("env", {})
    if not isinstance(build, dict) or not isinstance(env, dict):
        raise TypeError("Cargo build and env sections must be tables")
    return bool(
        {"target-dir", "build-dir"} & build.keys() or _ENV & env.keys()
    )


def findings(root: Path) -> list[str]:
    path = root / ".cargo/config.toml"
    if not path.is_file() or path.resolve() != path:
        return [
            ".cargo/config.toml: expected a local Rust build configuration"
        ]
    config = _config(path)
    build = config.get("build", {})
    env = config.get("env", {})
    if not isinstance(build, dict) or not isinstance(env, dict):
        raise TypeError("Cargo build and env sections must be tables")
    reports = []
    if (root / ".cargo/config").exists():
        reports.append(
            ".cargo/config: legacy configuration can override policy"
        )
    if build.get("target-dir") != _TARGET:
        reports.append(
            f".cargo/config.toml: build.target-dir must be {_TARGET}"
        )
    if "build-dir" in build or _ENV & env.keys():
        reports.append(".cargo/config.toml: conflicting Rust storage override")
    for rel in sources.repository_paths(root, sources.CODE_ROOTS):
        if rel.parent.name != ".cargo" or rel.name not in {
            "config",
            "config.toml",
        }:
            continue
        file = root / rel
        if file.resolve() != file:
            raise ValueError(f"{rel}: Cargo configuration traverses a symlink")
        if file.is_file() and _overrides(_config(file)):
            reports.append(f"{rel}: nested Rust storage override")
    return sorted(reports)


def check(root: Path) -> int:
    try:
        reports = findings(root)
    except (OSError, TypeError, ValueError, SubprocessError) as error:
        print(f"Static Rust storage check failed: {error}", file=sys.stderr)
        return 2
    for report in reports:
        print(report, file=sys.stderr)
    return int(bool(reports))
