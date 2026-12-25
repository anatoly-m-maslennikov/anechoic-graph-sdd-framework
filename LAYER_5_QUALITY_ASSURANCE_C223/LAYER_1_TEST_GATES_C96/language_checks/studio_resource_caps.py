"""Detect fixed quotas on the private Studio Beta processing path."""

import re
import sys
from pathlib import Path

BETA = Path("ENGINE_STUDIO_C200")
NATIVE = BETA / "DB_SERVER_C202/DB_KERNEL_C115/src"
PROJECTION = BETA / "PROCESSORS_C204/ATOM_AND_RELATION_PROJECTION_C217"
QUOTA = re.compile(
    r"\b(?:RLIMIT_(?:AS|DATA|CPU|FSIZE|RSS)|setrlimit|prlimit)\b"
    r"|--(?:memory(?:-swap)?|cpus|cpu-quota|cpu-period|cpuset-cpus|storage-opt)(?=[=\s\"'])"
    r"|\b(?:memory_limit|max_temp_directory_size|cpu_quota|disk_quota)\b"
    r"|\b(?:memory\.max|memory\.swap\.max|cpu\.max)\b"
    r"|\bulimit\s+(?:-[tdfmv]\b)",
    re.IGNORECASE,
)
PRIVATE_BOUNDS = {
    NATIVE / "c202.rs": r"\b(?:EXECUTE_LIMIT|C202_REPLY_LIMIT)\b|\b413\b|extended\.resize\(",
    NATIVE / "database/c202_execution.rs": r"\b(?:ReplyBudget|C202_REPLY_LIMIT)\b|materialized_rows\([^\n]*\bSome\(",
    BETA / "LIBRARIES/DB_ADAPTER_C209/db_adapter__shared.py": r"\b_MAX_REPLY\b|response\.read\(\s*[^)\s]",
    BETA / "ENGINE_RUNTIME_C201/project_discovery.py": r"\bCEILINGS\b|\bmax_(?:file_bytes|total_read_bytes|candidates)\b",
    BETA / "SOURCE_LOADERS_C203/ANECHOIC_LOADER_C211/load_anechoic/_file_capture.py": (
        r"\bmax_(?:file_bytes|total_read_bytes|candidates)\b|\b(?:dict\(CEILINGS\)|\*\*CEILINGS)"
    ),
    **{
        PROJECTION / name: r"\b(?:byteSize|utf8ByteSize)\s*(?:[≤<>]|>=|<=)|\b16777216\b"
        for name in ("BuildNativeProjection.lean", "ValidateBootstrapBatch.lean", "ValidateScopedAuthoring.lean")
    },
}


def _paths(root):
    for path in (root / BETA).rglob("*"):
        relative = path.relative_to(root)
        if (
            relative.is_relative_to(NATIVE.parent)
            or {"tests", "target", "__pycache__"}.intersection(relative.parts)
            or any(part.endswith("__tests") for part in relative.parts[:-1])
        ):
            continue
        if path.suffix in {".py", ".rs", ".lean", ".sh", ".toml"} and not path.name.startswith("test_"):
            yield relative
    yield from (path.relative_to(root) for path in (root / NATIVE / "c202").rglob("*.rs"))
    yield from PRIVATE_BOUNDS


def findings(root):
    for path in sorted(set(_paths(root))):
        text = (root / path).read_text(encoding="utf-8")
        private = PRIVATE_BOUNDS.get(path)
        for number, line in enumerate(text.splitlines(), 1):
            comment = {".rs": "//", ".lean": "--"}.get(path.suffix, "#")
            if line.lstrip().startswith(comment):
                continue
            if QUOTA.search(line) or (private and re.search(private, line)):
                yield f"{path}:{number}: fixed resource cap on the private Beta path"


def check(root):
    try:
        errors = list(findings(root))
    except (OSError, UnicodeError) as error:
        print(f"Beta resource cap check unavailable: {error}", file=sys.stderr)
        return 2
    for error in errors:
        print(error, file=sys.stderr)
    return int(bool(errors))


def main():
    from ..static_check_settings import load

    root = Path.cwd()
    try:
        mode = (load(root) or {}).get("studio_resource_caps")
    except (OSError, ValueError) as error:
        print(f"Beta resource cap Static configuration unavailable: {error}", file=sys.stderr)
        return 2
    if mode != "error":
        print("Beta builds require studio_resource_caps = error", file=sys.stderr)
        return 2
    return check(root)


if __name__ == "__main__":
    sys.exit(main())
