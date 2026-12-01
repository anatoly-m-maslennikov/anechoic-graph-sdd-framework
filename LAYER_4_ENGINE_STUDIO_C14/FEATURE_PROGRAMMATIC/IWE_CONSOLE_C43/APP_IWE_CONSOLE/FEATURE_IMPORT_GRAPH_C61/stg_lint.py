"""Check authored boundary declarations against a captured source inventory."""

from pathlib import PurePosixPath
import sys

from FEATURE_PROGRAMMATIC.runtime_contracts.runtime_contracts__shared import (
    check_realization_access,
)
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.structure.\
    structure__shared import (
        build_code_access_ownership,
    )  # fmt: skip

from .RESOLUTION.code_access_occurrences import code_access_occurrences
from .RESOLUTION.RESOLUTION__shared import resolve_realization
from .SOURCE_CAPTURE.SOURCE_CAPTURE__shared import capture
from .STATE_ANALYSIS.STATE_ANALYSIS__shared import _read, analyze_state
from .stg_boundaries import collect_call_sites
from .stg_call_boundaries import report_call_boundaries
from .storage_imports import report_storage_imports


def lint_realization(
    root,
    control_root,
    snapshot,
    config,
    import_component,
    check_state,
    require_state,
    *,
    check_calls=False,
    storage_import_owners=None,
):
    sources = capture(root, None, tuple(config.get("include", ())))
    folders = {
        folder for path in sources for folder in PurePosixPath(path).parents
    }
    packages, occurrences = set(), ()
    if import_component:
        roots = config.get("python_roots")
        packages, occurrences = code_access_occurrences(
            root,
            sources,
            tuple(roots) if roots is not None else None,
            python_image_imports=config.get("python_image_imports"),
        )
    ownership = build_code_access_ownership(
        root,
        control_root,
        snapshot,
        folders | packages,
        allow_unrealized=True,
    )
    imports = (
        _report_imports(ownership, sources, occurrences, import_component)
        if import_component
        else 0
    )
    state = (
        analyze_state(root, sources, ownership, require_lean=require_state)
        if check_state
        else []
    )
    result = (imports, state)
    if check_calls:
        result += (_report_calls(root, config, ownership, sources, snapshot),)
    if storage_import_owners is not None:
        result += (report_storage_imports(sources, storage_import_owners),)
    return result


def _report_calls(root, config, ownership, sources, snapshot):
    roots = config.get("python_roots")
    _, occurrences, *_ = resolve_realization(
        root,
        sources,
        tuple(roots) if roots is not None else None,
        python_image_imports=config.get("python_image_imports"),
    )
    sites = collect_call_sites(
        sources,
        occurrences,
        ownership,
        lambda path: _read(root, path, sources[path]),
    )
    return report_call_boundaries(snapshot.components, sites)


def _report_imports(ownership, sources, occurrences, component):
    if component not in ownership.entries:
        raise ValueError(
            f"Import checks require a realization for Component {component}"
        )
    scope = PurePosixPath(ownership.entries[component]["path"])
    failed = False
    incomplete = False
    for path, source in sources.items():
        if (
            PurePosixPath(path).is_relative_to(scope)
            and source.language
            in {"python", "javascript", "typescript", "svelte"}
            and source.status != "parsed"
        ):
            print(
                f"{path}: import analysis {source.status}: "
                f"{source.error_message or 'source unavailable'}",
                file=sys.stderr,
            )
            incomplete = True
    for (
        _,
        path,
        line,
        column,
        written,
        status,
        reason,
    ) in check_realization_access(ownership, sources, occurrences):
        if (
            line is None
            or not PurePosixPath(path).is_relative_to(scope)
            or status == "declared_bypass"
        ):
            continue
        print(
            f"{path}:{line}:{column + 1}: import {status}: {written} ({reason})",
            file=sys.stderr,
        )
        failed |= status in {"denied", "undeclared_bypass"}
    return 2 if incomplete else int(failed)
