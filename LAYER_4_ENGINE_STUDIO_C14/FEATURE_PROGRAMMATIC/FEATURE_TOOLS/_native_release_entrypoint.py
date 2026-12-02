"""Resolve the Local or Public Release entrypoint from a native Claim."""

import ast
from pathlib import Path
import re

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import (
        CEILINGS,
        PROJECT_CONFIG_DIRECTORY,
        ReadContext,
        formal_claim,
        native_header_view,
        parse_carrier,
        protected,
    )  # fmt: skip


def _parse_release_claim(source):
    statements = ast.parse(source).body
    call = (
        statements[0].value
        if len(statements) == 1 and isinstance(statements[0], ast.Expr)
        else None
    )
    if (
        not isinstance(call, ast.Call)
        or not isinstance(call.func, ast.Name)
        or call.func.id != "release_command"
        or call.args
        or len(call.keywords) != 2
    ):
        raise ValueError("Expected one release_command Formal Claim")
    fields = {
        kw.arg: kw.value.value
        for kw in call.keywords
        if isinstance(kw.value, ast.Constant)
    }
    if fields.keys() != {"operation", "entrypoint"}:
        raise ValueError(
            "Release command requires literal operation and entrypoint"
        )
    operation, entrypoint = fields["operation"], fields["entrypoint"]
    if (
        operation not in ("local", "public")
        or not isinstance(entrypoint, str)
        or not entrypoint.isprintable()
    ):
        raise ValueError("Invalid release command operation or entrypoint")
    path = Path(entrypoint)
    if (
        path.is_absolute()
        or ".." in path.parts
        or protected(path)
        or path.suffix != ".py"
        or path.as_posix() != entrypoint
    ):
        raise ValueError(
            "Release entrypoint must be a Project-relative Python file"
        )
    return operation, path


def declared_release_entrypoint(selection, operation):
    reader = ReadContext(
        roots=[str(selection.control_root)], limits=dict(CEILINGS)
    )
    entrypoints = []
    for path in reader.inventory_shallow(
        selection.control_root / PROJECT_CONFIG_DIRECTORY
    ):
        carrier = parse_carrier(reader.read(path), path)
        header = native_header_view(carrier.metadata)
        atom_id = header.get("identity", {}).get("atom_id", "")
        if (
            not re.fullmatch(
                rf"{re.escape(selection.project_prefix)}-[PC]-[0-9]+", atom_id
            )
            or header.get("context", {}).get("template") != "workflow"
            or header.get("state", {}).get("status") != "active"
        ):
            continue
        source = formal_claim(carrier.body, required=False)
        if source is not None and re.search(r"\brelease_command\s*\(", source):
            declared_operation, entrypoint = _parse_release_claim(source)
            if declared_operation == operation:
                entrypoints.append(entrypoint)
    if len(entrypoints) != 1:
        raise ValueError(
            f"Expected one Active Project Config claim for {operation} release"
        )
    entrypoint = entrypoints[0]
    script = selection.root / entrypoint
    if not script.is_file() or script.resolve() != script:
        raise ValueError("Declared release entrypoint is unavailable")
    return entrypoint
