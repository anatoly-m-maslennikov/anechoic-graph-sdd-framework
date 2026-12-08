"""Find review inputs and candidate tests for changed source paths."""

from pathlib import PurePosixPath


def _path_value(path):
    if not isinstance(path, str) or not path or "\x00" in path or "\\" in path:
        raise ValueError("Expected a Project-relative changed path")
    normalized = PurePosixPath(path)
    if path == "." or normalized.is_absolute() or ".." in normalized.parts:
        raise ValueError("Expected a Project-relative changed path")
    return "('" + normalized.as_posix().replace("'", "''") + "')"


def change_context_sql(paths):
    if not isinstance(paths, list) or not 1 <= len(paths) <= 100:
        raise ValueError("Provide one to 100 changed paths")
    values = ", ".join(map(_path_value, paths))
    return f"""
WITH changed(path) AS (
    SELECT DISTINCT path FROM (VALUES {values}) AS inputs(path)
),
sources AS (
    SELECT c.path, n.node_key, n.package_key, p.relative_path AS package_path
    FROM changed c LEFT JOIN main.import_nodes n ON n.relative_path = c.path
        AND n.kind = 'module'
    LEFT JOIN main.import_nodes p ON p.node_key = n.package_key
),
impacted AS (
    SELECT path, node_key, package_key FROM sources WHERE node_key IS NOT NULL
    UNION
    SELECT s.path, caller.node_key, caller.package_key
    FROM sources s JOIN main.import_edges e ON e.target_key = s.node_key AND NOT e.derived
    JOIN main.import_nodes caller ON caller.node_key = e.source_key AND caller.kind = 'module'
),
tests AS (
    SELECT DISTINCT i.path, t.relative_path
    FROM impacted i JOIN main.tested_by_edges e ON e.source_key IN (i.node_key, i.package_key)
    JOIN main.import_nodes t ON t.node_key = e.target_key
    WHERE t.relative_path IS NOT NULL
),
locations AS (
    SELECT DISTINCT s.path, caller.relative_path, occurrence.line
    FROM sources s JOIN main.module_imports occurrence
      ON occurrence.target_key = s.node_key AND occurrence.line IS NOT NULL
      AND occurrence.resolution_status = 'internal'
    JOIN main.import_nodes caller ON caller.node_key = occurrence.source_key
),
changed_spec AS (
    SELECT DISTINCT c.path, r.exact_ref AS ref
    FROM changed c JOIN main.atoms a
      ON c.path = concat_ws('/', nullif(a.relative_path, ''), a.filename)
    JOIN main.native_references r ON r.reference = a.reference
    WHERE split_part(r.exact_ref, '-', 2) = 'S'
),
pins AS (
    SELECT DISTINCT s.path, r.exact_ref AS ref,
           concat_ws('/', nullif(a.relative_path, ''), a.filename) AS evidence_path
    FROM sources s JOIN main.implementation_rmedo b
      ON b.owner_path IN (s.path, s.package_path)
    JOIN main.native_references r ON r.exact_ref = concat(b.atom_id, '@', b.version)
    JOIN main.atoms a ON a.reference = r.reference AND a."header.state.status" = 'active'
)
SELECT 'test_candidate' AS kind, path, relative_path AS evidence_path, NULL AS ref, NULL::BIGINT AS line FROM tests
UNION ALL
SELECT 'spec_pin', path, evidence_path, ref, NULL FROM pins
UNION ALL
SELECT 'changed_spec', path, path, ref, NULL FROM changed_spec
UNION ALL
SELECT 'direct_import', path, relative_path, NULL, line FROM locations
UNION ALL
SELECT 'no_active_binding', c.path, NULL, NULL, NULL
FROM changed c WHERE NOT EXISTS (SELECT 1 FROM pins p WHERE p.path = c.path)
UNION ALL
SELECT 'no_test_edge', c.path, NULL, NULL, NULL
FROM changed c WHERE NOT EXISTS (SELECT 1 FROM tests t WHERE t.path = c.path)
UNION ALL
SELECT 'path_not_indexed', path, NULL, NULL, NULL FROM sources s
WHERE node_key IS NULL AND NOT EXISTS (SELECT 1 FROM changed_spec c WHERE c.path = s.path)
ORDER BY path, kind, evidence_path, ref, line
"""
