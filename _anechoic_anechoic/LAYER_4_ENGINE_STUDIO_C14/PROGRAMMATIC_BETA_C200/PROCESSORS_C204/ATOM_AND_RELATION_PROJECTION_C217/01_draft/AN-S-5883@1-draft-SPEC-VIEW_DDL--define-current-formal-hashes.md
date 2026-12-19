---
atom_family: SPEC
atom_id: AN-S-5883
container:
  component: C217
tier: 2
context:
  template: view_ddl
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-17T10:56:22.704816+00:00'
---
## Summary

Define Current formal hashes

## Purpose

Use the active published revision and its admitted formal sections. Hash the section text in DuckDB. Use the parsed row's stored update time.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C217", "atom_processor.mrt_current_hashes"⟩
```

## Formal DDL

```sql
CREATE VIEW atom_processor.mrt_current_hashes AS
SELECT
    atom."Header.Identity.ID" AS id,
    atom."Header.Revision.version" AS version,
    formal.key AS section,
    sha256(json_extract_string(formal.value, '$')) AS hash,
    parsed.updated_at
FROM atom_processor.mrt_atoms AS atom
JOIN atom_processor.int_parsed_atoms AS parsed
    ON parsed.id = atom."Header.Identity.ID" AND parsed.version = atom."Header.Revision.version"
CROSS JOIN LATERAL json_each(parsed.formal_sections) AS formal
WHERE atom."Header.Revision.status" = 'active'
  AND formal.key IN ('identity', 'contract', 'solution', 'formal_endpoints', 'formal_claim')
  AND json_type(formal.value) = 'VARCHAR';
```
