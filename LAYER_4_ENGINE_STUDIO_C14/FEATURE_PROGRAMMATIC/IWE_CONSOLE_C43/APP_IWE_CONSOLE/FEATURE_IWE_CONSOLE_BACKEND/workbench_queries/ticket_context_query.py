"""Resolve a Ticket's authored scope and Realization evidence."""

import re


def ticket_context_sql(reference):
    if not re.fullmatch(
        r"[A-Z]+-T-[0-9]+(?:@[1-9][0-9]*(?:-draft)?)?", reference
    ):
        raise ValueError(
            "A stable Ticket ID or exact Ticket revision is required"
        )
    reference_column = "exact_ref" if "@" in reference else "stable_ref"
    return f"""
WITH RECURSIVE
ticket AS (
    SELECT a.reference, r.exact_ref, a."header.state.status" AS status,
           concat_ws('/', nullif(a.relative_path, ''), a.filename) AS path
    FROM main.atoms a JOIN main.native_references r USING (reference)
    WHERE r.{reference_column} = '{reference}'
),
owners(kind, ref) AS (
    SELECT 'Atom', reference FROM ticket
    UNION
    SELECT e.target_kind, e.target_ref
    FROM owners o JOIN main.relations e
      ON e.source_kind = o.kind AND e.source_ref = o.ref
    WHERE o.kind = 'Atom' AND NOT e.derived
      AND e.relation_type IN ('IS_CONTAINED_BY', 'CONTAINED_BY')
),
component AS (
    SELECT c.component_id, c.manifest_ref, c.manifest_path
    FROM owners o JOIN main.components c ON c.component_id = o.ref
    WHERE o.kind = 'Component'
),
spec AS (
    SELECT c.component_id, r.exact_ref, a."header.state.version" AS revision,
           concat_ws('/', nullif(a.relative_path, ''), a.filename) AS path
    FROM component c
    JOIN main.relations e ON e.target_kind = 'Component'
      AND e.target_ref = c.component_id AND e.source_kind = 'Atom'
      AND NOT e.derived AND e.relation_type IN ('IS_CONTAINED_BY', 'CONTAINED_BY')
    JOIN main.atoms a ON a.reference = e.source_ref
    JOIN main.native_references r ON a.reference = r.reference
    WHERE a."header.state.status" = 'active' AND split_part(r.exact_ref, '-', 2) = 'S'
    UNION
    SELECT c.component_id, r.exact_ref, a."header.state.version",
           concat_ws('/', nullif(a.relative_path, ''), a.filename)
    FROM component c JOIN main.native_references r ON r.exact_ref = c.manifest_ref
    JOIN main.atoms a ON a.reference = r.reference
    WHERE a."header.state.status" = 'active'
),
bindings AS (
    SELECT DISTINCT s.component_id, s.exact_ref, b.owner_path, b.entry_kind
    FROM spec s JOIN main.implementation_rmedo b
      ON b.atom_id = split_part(s.exact_ref, '@', 1) AND b.version = s.revision
),
tests AS (
    SELECT DISTINCT b.component_id, b.exact_ref, test.relative_path
    FROM bindings b JOIN main.import_nodes code ON code.relative_path = b.owner_path
    JOIN main.tested_by_edges e ON e.source_key IN (code.node_key, code.package_key)
    JOIN main.import_nodes test ON test.node_key = e.target_key
    WHERE test.relative_path IS NOT NULL
),
evidence AS (
    SELECT 0 AS priority, 'ticket' AS kind, NULL AS component_id,
           exact_ref AS ref, path, status AS detail FROM ticket
    UNION ALL
    SELECT 1, 'component', component_id, manifest_ref, manifest_path, NULL FROM component
    UNION ALL
    SELECT 2, 'endpoint', c.component_id, c.manifest_ref, coalesce(json_extract_string(ep.value, '$.path'), b.relative_path), ep.key
    FROM component c JOIN mrt.boundary_declarations b
      ON b.owner_kind = 'Component' AND b.owner_id = c.component_id
    CROSS JOIN LATERAL json_each(b.io, '$.server') ep
    WHERE b.spec_ref = c.manifest_ref
    UNION ALL
    SELECT 3, 'implementation', component_id, exact_ref, owner_path, entry_kind FROM bindings
    UNION ALL
    SELECT 4, 'test', component_id, exact_ref, relative_path, NULL FROM tests
    UNION ALL
    SELECT 5, 'spec', s.component_id, s.exact_ref, s.path,
           CASE WHEN EXISTS (SELECT 1 FROM bindings b WHERE b.exact_ref = s.exact_ref)
                THEN 'bound' ELSE 'no_binding' END
    FROM spec s
    UNION ALL
    SELECT 1, 'issue', NULL, exact_ref, path, 'no_component'
    FROM ticket WHERE NOT EXISTS (SELECT 1 FROM component)
)
SELECT kind, component_id, ref, path, detail
FROM evidence ORDER BY priority, component_id, ref, path, detail
"""
