"""Report captured imports of raw storage libraries."""

from pathlib import PurePosixPath
import sys

from pydantic import BaseModel, ConfigDict, field_validator


class StorageImportOwners(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    filesystem: list[str]
    database: list[str]

    @field_validator("filesystem", "database")
    @classmethod
    def project_paths(cls, paths):
        for path in paths:
            if (
                not path
                or "\\" in path
                or path.startswith("/")
                or any(part in ("", ".", "..") for part in path.split("/"))
            ):
                raise ValueError(
                    "owner paths must be normalized Project paths"
                )
        return paths


_PY_FILESYSTEM = {"glob", "shutil", "tempfile"}
_PY_DATABASE = {
    "asyncpg",
    "duckdb",
    "mysql",
    "psycopg",
    "psycopg2",
    "pymssql",
    "pymysql",
    "sqlite3",
}
_OS_FILESYSTEM = {
    "access",
    "chmod",
    "chown",
    "fchmod",
    "fchown",
    "fdopen",
    "fstat",
    "lstat",
    "makedirs",
    "mkdir",
    "open",
    "read",
    "readlink",
    "remove",
    "removedirs",
    "rename",
    "renames",
    "replace",
    "rmdir",
    "scandir",
    "stat",
    "symlink",
    "unlink",
    "walk",
    "write",
    "listdir",
}
_WEB_DATABASE = {
    "@duckdb/node-api",
    "@duckdb/duckdb-wasm",
    "better-sqlite3",
    "duckdb",
    "node:sqlite",
    "sqlite",
    "sqlite3",
}


def _member(module, candidate, separator):
    return module == candidate or module.startswith(candidate + separator)


def _python_category(site):
    module, name = site.module, site.name
    if site.level:
        return None
    if any(_member(module, item, ".") for item in _PY_DATABASE):
        return "database"
    if any(_member(module, item, ".") for item in _PY_FILESYSTEM):
        return "filesystem"
    if module == "pathlib" and name in {
        "Path",
        "PosixPath",
        "WindowsPath",
    }:
        return "filesystem"
    if module == "io" and name in {"open", "FileIO"}:
        return "filesystem"
    if module == "os" and name in _OS_FILESYSTEM:
        return "filesystem"
    return None


def _category(language, site):
    module, name = site.module, site.name
    if language == "python":
        return _python_category(site)
    if language in {"javascript", "typescript", "svelte"}:
        if site.type_only:
            return None
        if any(_member(module, item, "/") for item in _WEB_DATABASE):
            return "database"
        if any(_member(module, item, "/") for item in ("fs", "node:fs")):
            return "filesystem"
    elif language == "rust" and (name or "").startswith(
        ("rust_use:", "rust_external")
    ):
        if any(_member(module, item, "::") for item in ("duckdb", "rusqlite")):
            return "database"
        if any(
            _member(module, item, "::") for item in ("std::fs", "tokio::fs")
        ):
            return "filesystem"
    return None


def report_storage_imports(sources, owners):
    findings = 0
    unsupported_rust = 0
    for path, source in sorted(sources.items()):
        parts = PurePosixPath(path).parts
        if (
            not parts
            or parts[0] != "LAYER_4_ENGINE_STUDIO_C14"
            or any(
                part.endswith("__tests") or part == "test_support"
                for part in parts
            )
            or PurePosixPath(path).stem.endswith("test_support")
        ):
            continue
        if source.language == "rust" and source.status != "parsed":
            unsupported_rust += 1
        if source.status != "parsed":
            continue
        for site in source.imports:
            category = _category(source.language, site)
            if category is None or any(
                path == owner or path.startswith(owner + "/")
                for owner in getattr(owners, category)
            ):
                continue
            print(
                f"{path}:{site.line}:{site.column + 1}: "
                f"storage import {category}: {site.module}"
                + (
                    f".{site.name}"
                    if source.language == "python" and site.name
                    else ""
                ),
                file=sys.stderr,
            )
            findings += 1
    print(f"storage imports: {findings} findings", file=sys.stderr)
    if unsupported_rust:
        print(
            f"storage imports: {unsupported_rust} Rust sources unavailable "
            "for import analysis",
            file=sys.stderr,
        )
    return int(bool(findings))
