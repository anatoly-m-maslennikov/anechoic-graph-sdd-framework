"""Project component manifests into the native query store."""

import json
import re

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.ADAPTERS_C30.ADAPTERS_C30__shared \
    import (
        ParsedCarrier,
        component_contract_fences,
        manifest_inputs,
        manifest_purpose,
        native_header_view,
        parse_component_manifest,
        source_markdown,
    )  # fmt: skip


def _component_manifest(row):
    if (
        row["status_group"] != "Current"
        or row["tier"] not in (0, 1, 4)
        or row["id"].split("-")[1] != "S"
    ):
        return None
    context = native_header_view(row["header_json"])["context"]
    if (
        context.get("template") != "component_manifest"
        or context.get("lens") != "SPEC"
    ):
        return None
    owner = context["container"].get("component")
    if owner is None:
        return None
    try:
        body = source_markdown(row)
        fields, purpose = parse_component_manifest(
            body, tier=row["tier"] or None
        )
        has_contract = (
            row["tier"] == 1 and component_contract_fences(body) is not None
        )
    except ValueError:
        return None
    values = _component_values(fields)
    if values is None:
        return None
    cid, name, layer, lenses = values
    boundaries = fields.get("boundaries")
    ref = row["_exact_ref"]
    return (
        cid,
        name,
        owner,
        layer,
        lenses,
        None if boundaries is None else json.dumps(boundaries),
        ref,
        row["source_path"],
        [ref] if purpose else [],
        has_contract,
    )


def _component_values(fields):
    cid = fields.get("component_id")
    name, layer, lenses = (
        fields.get("name"),
        fields.get("layer"),
        fields.get("lens_whitelist"),
    )
    if not (
        isinstance(cid, str)
        and re.fullmatch(r"C[0-9]+", cid)
        and isinstance(name, str)
        and name.strip()
        and (layer is None or type(layer) is int)
        and (
            lenses is None
            or isinstance(lenses, list)
            and all(isinstance(lens, str) for lens in lenses)
        )
    ):
        return None
    return cid, name, layer, lenses


def _root_manifest(rows, selection):
    if selection is None:
        return None
    path = selection.manifest_path.relative_to(selection.root).as_posix()
    row = next((row for row in rows if row["source_path"] == path), None)
    if row is None or row["_exact_ref"] != selection.manifest_ref:
        raise ValueError("Selected Project Manifest is missing from capture")
    body = source_markdown(row)
    if row.get("_source_sha256") != selection.manifest_sha256:
        raise ValueError(
            "Selected Project Manifest differs from its startup pin"
        )
    carrier = ParsedCarrier(
        text=body, frontmatter="", body=body, metadata=row["header_json"]
    )
    fields, owner = manifest_inputs(selection.manifest_path, carrier)
    ref = row["_exact_ref"]
    return (
        owner,
        selection.project_name,
        None,
        None,
        fields.get("lens_whitelist"),
        None,
        ref,
        path,
        [ref] if manifest_purpose(body) else [],
        False,
    )


def _write_components(connection, rows, selection=None) -> None:
    manifests = [
        entry
        for row in rows
        if (entry := _component_manifest(row)) is not None
    ]
    root = _root_manifest(rows, selection)
    if root is not None:
        manifests.append(root)
    connection.execute(
        """CREATE OR REPLACE TABLE main.components (
            component_id VARCHAR, name VARCHAR, parent_component_id VARCHAR,
            layer BIGINT, lens_whitelist VARCHAR[], boundaries JSON,
            manifest_ref VARCHAR, manifest_path VARCHAR,
            purpose_refs VARCHAR[], has_contract BOOLEAN
        )"""
    )
    if manifests:
        connection.executemany(
            "INSERT INTO main.components "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            manifests,
        )


def replace_component_metrics(connection, measurements) -> None:
    """Publish three Spec ratios per Component and Realization denominator."""
    connection.execute(
        """CREATE OR REPLACE TABLE main.component_metrics AS
        WITH sizes AS (
            SELECT unnest(?::VARCHAR[]) AS component_id,
                   unnest(?::BIGINT[]) AS spec_full_bytes,
                   unnest(?::BIGINT[]) AS spec_body_bytes,
                   unnest(?::BIGINT[]) AS spec_body_lines,
                   unnest(?::BIGINT[]) AS implementation_bytes,
                   unnest(?::BIGINT[]) AS implementation_lines,
                   unnest(?::BIGINT[]) AS test_code_bytes,
                   unnest(?::BIGINT[]) AS test_code_lines,
                   unnest(?::BIGINT[]) AS test_asset_bytes,
                   unnest(?::BIGINT[]) AS test_asset_lines
        )
        SELECT component_id, denominator,
               spec_full_bytes / 1000 AS spec_full_kb,
               spec_body_bytes / 1000 AS spec_body_kb,
               spec_body_lines,
               code_bytes / 1000 AS realization_kb,
               code_lines AS realization_lines,
               spec_full_bytes / nullif(code_bytes, 0) AS spec_full_kb_ratio,
               spec_body_bytes / nullif(code_bytes, 0) AS spec_body_kb_ratio,
               spec_body_lines / nullif(code_lines, 0) AS spec_body_lines_ratio
        FROM sizes, LATERAL (VALUES
            ('implementation', implementation_bytes, implementation_lines),
            ('test_code', test_code_bytes, test_code_lines),
            ('test_assets', test_asset_bytes, test_asset_lines),
            ('tests', test_code_bytes + test_asset_bytes, test_code_lines + test_asset_lines),
            ('implementation_and_tests', implementation_bytes + test_code_bytes + test_asset_bytes,
             implementation_lines + test_code_lines + test_asset_lines)
        ) AS population(denominator, code_bytes, code_lines)
        """,
        [[row[index] for row in measurements] for index in range(10)],
    )
