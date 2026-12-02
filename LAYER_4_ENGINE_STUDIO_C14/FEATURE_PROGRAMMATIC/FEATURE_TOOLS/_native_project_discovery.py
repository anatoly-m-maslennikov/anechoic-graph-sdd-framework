"""Discover native Project control roots and root Manifest matches."""

import os
from pathlib import Path

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import (
        ProjectSelectionError,
        ReadContext,
        active_manifest_carriers,
        manifest_inputs,
        manifest_state_fields,
        manifest_sources,
        native_header_view,
        open_regular,
    )  # fmt: skip

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.project_manifest__pub \
    import manifest_summary_fields  # fmt: skip


def is_native_control_name(name: str) -> bool:
    return any(
        name.startswith(prefix) and len(name) > len(prefix)
        for prefix in (".anechoic_", "_anechoic_")
    )


_RESERVED = {
    ".anechoic_new",
    ".anechoic_legacy",
    ".anechoic_legacy_archive",
    ".anechoic_runtime",
    ".anechoic_tmp",
}
_RESERVED |= {"_" + name[1:] for name in _RESERVED}


def _has_manifest(reader: ReadContext, control: Path) -> bool:
    for path, carrier in manifest_sources(reader, control):
        context = native_header_view(carrier.metadata).get("context")
        if (
            isinstance(context, dict)
            and context.get("template") == "project_manifest"
        ):
            return True
        if (
            "atom_family" not in carrier.metadata
            and "PROJECT_MANIFEST" in path.name
        ):
            return True
    return False


def _control_roots(root, reader):
    descriptor = open_regular(root, directory=True)
    try:
        with os.scandir(descriptor) as entries:
            controls = []
            for entry in entries:
                reader.checkpoint()
                if (
                    is_native_control_name(entry.name)
                    and entry.name not in _RESERVED
                ):
                    if entry.is_symlink():
                        raise ProjectSelectionError(
                            "Project control candidates must not be symlinks"
                        )
                    if entry.is_dir(follow_symlinks=False):
                        controls.append(Path(entry.name))
                        if len(controls) > 64:
                            raise ProjectSelectionError(
                                "Project control candidates exceed the host "
                                "ceiling"
                            )
        return sorted(controls)
    finally:
        os.close(descriptor)


def _root_manifest_matches(reader, root, controls):
    sources = active_manifest_carriers(reader, root, root_candidates=True)
    candidate = next(sources, None)
    if candidate is None or next(sources, None) is not None:
        raise ProjectSelectionError(
            "A unique native Project Manifest is required"
        )
    fields, _ = manifest_inputs(*candidate)
    name = fields["name"].casefold()
    parameters = fields.get("parameters", {})
    project = (
        parameters.get("project") if isinstance(parameters, dict) else None
    )
    root_settings = project.get("root") if isinstance(project, dict) else None
    markers = [".", "_"]
    if isinstance(root_settings, dict) and "prefix" in root_settings:
        marker = {"dot": ".", "underscore": "_"}.get(root_settings["prefix"])
        if marker is None:
            raise ProjectSelectionError(
                "Project Manifest root prefix contradicts the selection"
            )
        markers = [marker]
    return [
        relative
        for relative in controls
        if relative.name in {f"{marker}anechoic_{name}" for marker in markers}
    ]


def _manifest_validation_fields(
    path, carrier, require_state, require_header, require_summary
):
    fields, component_id = manifest_inputs(path, carrier)
    if require_state or require_header:
        fields.update(
            manifest_state_fields(carrier, include_header=require_header)
        )
    if require_summary:
        fields.update(manifest_summary_fields(carrier))
    return fields, component_id
