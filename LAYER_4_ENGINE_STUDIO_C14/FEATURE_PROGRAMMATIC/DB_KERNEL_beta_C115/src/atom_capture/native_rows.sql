INSERT INTO internal.native_exact_refs
SELECT parsed->>'ref', exact_ref FROM stg.atoms WHERE admitted;

CREATE OR REPLACE TEMP VIEW c115_projected_atoms AS
WITH records AS (
    SELECT relative_path,
        CASE WHEN contains(relative_path, '/') THEN regexp_replace(relative_path, '/[^/]+$', '') ELSE '.' END AS directory,
        regexp_extract(relative_path, '[^/]+$') AS filename, status_group, parsed,
        parsed->>'ref' AS reference,
        coalesce(normalized.header, parsed->'header_json') AS header,
        list_filter((parsed->'content_properties_json')::JSON[],
            lambda r: (r->'property_path') = '["summary"]'::JSON)[1] AS summary_record,
        regexp_extract_all(decode(body), '[^\r\n]*(?:\r\n|\r|\n)|[^\r\n]+$') AS body_lines
    FROM stg.atoms LEFT JOIN c115_normalized_headers normalized USING (relative_path) WHERE admitted
), summaries AS (
    SELECT *,
        nullif(trim(array_to_string(list_slice(body_lines, (summary_record->>'_body_start_line')::BIGINT + 1,
            (summary_record->>'_end_line')::BIGINT), ''), ' ' || chr(9) || chr(10) || chr(13)), '') AS summary
    FROM records
), grouped AS (
    SELECT source_ref, relation_type,
        to_json(list(struct_pack(derived := derived, kind := target_kind, reference := target_ref)
                     ORDER BY target_kind, target_ref, derived)) AS targets
    FROM main.relations WHERE source_kind='Atom' GROUP BY source_ref, relation_type
), outgoing AS (
    SELECT source_ref, to_json(map_from_entries(list(struct_pack(key := relation_type, value := targets) ORDER BY relation_type))) AS relations
    FROM grouped GROUP BY source_ref
)
SELECT directory AS relative_path, filename, status_group, reference,
    /* C115 HEADER *//* C115 CONTENT START */CASE WHEN (header->>'$.context.template') = 'component_seed_manifest' THEN
        coalesce((list_filter((parsed->'content_properties_json')::JSON[],
            lambda r: (r->>'heading_level') = '1')[1])->>'heading', summary)
    ELSE summary END AS "content.summary",/* C115 CONTENT END */
    coalesce(relations, '{}'::JSON) AS "header.relations"
FROM summaries LEFT JOIN outgoing ON reference=source_ref /* C115 CONTENT JOIN */;
