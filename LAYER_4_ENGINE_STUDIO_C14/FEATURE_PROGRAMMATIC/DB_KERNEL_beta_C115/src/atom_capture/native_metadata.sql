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
    WHERE admitted AND status_group = 'Current' AND regexp_full_match(json_extract_string(parsed, '$.id'), '[A-Z]+-S-[0-9]+')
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

CREATE OR REPLACE VIEW mrt.atom_references AS SELECT * FROM main.native_references;
CREATE OR REPLACE VIEW mrt.atom_graph_relations AS SELECT * FROM main.relations;
CREATE OR REPLACE VIEW mrt.components AS SELECT * FROM main.components;
CREATE OR REPLACE VIEW mrt.component_seeds AS SELECT * FROM main.component_seeds;
CREATE SCHEMA IF NOT EXISTS biz;
CREATE OR REPLACE VIEW biz.component_metrics AS SELECT * FROM main.component_metrics;
