INSERT INTO internal.native_exact_refs
SELECT parsed->>'ref', exact_ref FROM stg.atoms WHERE admitted;

CREATE OR REPLACE TEMP VIEW c115_projected_atoms AS
WITH records AS (
    SELECT relative_path,
        CASE WHEN contains(relative_path, '/') THEN regexp_replace(relative_path, '/[^/]+$', '') ELSE '.' END AS directory,
        regexp_extract(relative_path, '[^/]+$') AS filename, status_group, parsed,
        parsed->>'ref' AS reference, parsed->'header_json' AS header,
        list_filter((parsed->'content_properties_json')::JSON[],
            lambda r: (r->'property_path') = '["summary"]'::JSON)[1] AS summary_record,
        string_split(decode(body), chr(10)) AS body_lines
    FROM stg.atoms WHERE admitted
), grouped AS (
    SELECT source_ref, relation_type,
        to_json(list(struct_pack(derived := derived, kind := target_kind, reference := target_ref)
                     ORDER BY target_kind, target_ref, derived)) AS targets
    FROM main.relations WHERE source_kind='Atom' GROUP BY source_ref, relation_type
), outgoing AS (
    SELECT source_ref, json_group_object(relation_type, targets) AS relations
    FROM (SELECT * FROM grouped ORDER BY relation_type) GROUP BY source_ref
)
SELECT directory AS relative_path, filename, status_group, reference,
    header->>'atom_family' AS "header.atom_family",
    header->>'atom_id' AS "header.atom_id",
    header->>'$.container.component' AS "header.container.component",
    header->'$.context.container' AS "header.context.container",
    header->>'$.context.container.component' AS "header.context.container.component",
    header->>'$.context.lens' AS "header.context.lens",
    header->>'$.context.template' AS "header.context.template",
    header->>'$.identity.atom_id' AS "header.identity.atom_id",
    header->>'$.state.status' AS "header.state.status",
    header->>'$.state.updated_at' AS "header.state.updated_at",
    try_cast(header->>'$.state.version' AS BIGINT) AS "header.state.version",
    try_cast(header->>'tier' AS BIGINT) AS "header.tier",
    nullif(trim(array_to_string(list_slice(body_lines,
        (summary_record->>'_body_start_line')::BIGINT + 1,
        (summary_record->>'_end_line')::BIGINT), chr(10)), ' ' || chr(9) || chr(10) || chr(13)), '') AS "content.summary",
    coalesce(relations, '{}'::JSON) AS "header.relations"
FROM records LEFT JOIN outgoing ON reference=source_ref;

INSERT INTO main.atoms SELECT *, sha256(to_json(r)::VARCHAR) FROM c115_projected_atoms r;
DROP VIEW c115_projected_atoms;

DELETE FROM main.component_seeds;
INSERT INTO main.component_seeds
SELECT p.key, json_extract_string(p.value, '$.component'),
       json_extract_string(p.value, '$.ref'), json_extract_string(p.value, '$.fields.purpose'),
       coalesce(json_type(p.value, '$.fields.solution') <> 'NULL', false)
FROM ontology.applicable_model m, json_each(m.structure, '$.packages') p;

WITH RECURSIVE containers AS (
    SELECT parsed->>'ref' AS atom_ref, containment->>'target_kind' AS kind,
           containment->>'target_ref' AS owner, [parsed->>'ref'] AS visited
    FROM stg.atoms
    WHERE admitted AND status_group = 'Current' AND json_extract_string(parsed, '$.header_json.atom_family') = 'SPEC'
    UNION ALL
    SELECT c.atom_ref, p.containment->>'target_kind', p.containment->>'target_ref',
           list_append(c.visited, c.owner)
    FROM containers c JOIN stg.atoms p ON (p.parsed->>'ref') = c.owner AND p.admitted
    WHERE c.kind = 'Atom' AND NOT list_contains(c.visited, c.owner)
), bodies AS (
    SELECT c.owner, (a.parsed->>'_source_bytes')::BIGINT AS full_bytes,
           octet_length(a.body) AS body_bytes,
           replace(replace(decode(a.body), chr(13) || chr(10), chr(10)), chr(13), chr(10)) AS lines
    FROM containers c JOIN stg.atoms a ON (a.parsed->>'ref') = c.atom_ref AND a.admitted
    WHERE c.kind = 'Component'
), totals AS (
    SELECT owner, sum(full_bytes) AS full_bytes, sum(body_bytes) AS body_bytes,
           sum(CASE WHEN lines = '' OR contains(lines, chr(0)) THEN 0
                    ELSE len(string_split(lines, chr(10))) - CASE WHEN ends_with(lines, chr(10)) THEN 1 ELSE 0 END
               END) AS body_lines
    FROM bodies GROUP BY owner
)
UPDATE main.component_metrics m SET spec_full_kb=t.full_bytes / 1000, spec_body_kb=t.body_bytes / 1000,
    spec_body_lines=t.body_lines, spec_full_kb_ratio=t.full_bytes / nullif(round(realization_kb * 1000), 0),
    spec_body_kb_ratio=t.body_bytes / nullif(round(realization_kb * 1000), 0),
    spec_body_lines_ratio=t.body_lines / nullif(realization_lines, 0)
FROM totals t WHERE m.component_id=t.owner;

CREATE OR REPLACE VIEW mrt.atoms AS SELECT * FROM main.atoms;
CREATE OR REPLACE VIEW mrt.atom_references AS SELECT * FROM main.native_references;
CREATE OR REPLACE VIEW mrt.atom_graph_relations AS SELECT * FROM main.relations;
CREATE OR REPLACE VIEW mrt.components AS SELECT * FROM main.components;
CREATE OR REPLACE VIEW mrt.component_seeds AS SELECT * FROM main.component_seeds;
CREATE SCHEMA IF NOT EXISTS biz;
CREATE OR REPLACE VIEW biz.component_metrics AS SELECT * FROM main.component_metrics;
