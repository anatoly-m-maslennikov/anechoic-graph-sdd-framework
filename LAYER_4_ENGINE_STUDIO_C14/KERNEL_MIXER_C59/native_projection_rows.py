"""Build changed native rows for projection."""

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import NativeCapture  # fmt: skip
from .native_relation_projection import _relation_bindings


def _native_rows(capture, relation_types, inverse, project_rows):
    rows = project_rows(capture, relation_types, inverse)
    for row in rows:
        summaries = [
            record
            for record in row["content_properties_json"]
            if record.get("property_path") == ["summary"]
        ]
        if len(summaries) > 1:
            row["content_properties_json"] = [
                record
                for record in row["content_properties_json"]
                if record.get("property_path") != ["summary"]
                or record is summaries[0]
            ]
    return rows


def _changed_native_rows(
    capture, paths, relation_types, inverses, project_rows
):
    inverse = _relation_bindings(relation_types, inverses)
    touched = {path.as_posix() for path in paths}
    changed_atoms = [
        row for row in capture.atoms if row["source_path"] in touched
    ]
    changed_refs = {row["ref"] for row in changed_atoms}
    changed_capture = NativeCapture(
        changed_atoms,
        [
            edge
            for edge in capture.containment
            if edge["source_ref"] in changed_refs
        ],
        {},
    )
    rows = _native_rows(changed_capture, relation_types, inverse, project_rows)
    return touched, rows


def _components_changed(old_changed, new_changed):
    from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
        import native_header_view  # fmt: skip

    def component_manifest(row):
        return native_header_view(row["header_json"])["context"].get(
            "template"
        ) in {
            "component_manifest",
            "project_manifest",
        }

    return any(
        component_manifest(row)
        for row in [*old_changed.values(), *new_changed.values()]
    )
