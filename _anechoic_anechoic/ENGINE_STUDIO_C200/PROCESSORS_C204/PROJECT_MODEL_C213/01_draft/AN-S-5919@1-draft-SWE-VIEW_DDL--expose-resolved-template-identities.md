---
atom_family: SPEC
atom_id: AN-S-5919
container:
  component: C213
tier: 2
context:
  template: view_ddl
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-24T11:41:51Z'
---

## Summary

Expose resolved Template identities

## Purpose

Expose the committed Template identifier, address, scope and default formal
language on the current Model basis. Read the resolved catalog owned by C213;
do not resolve or admit a Template through this view.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C213", "canon.v_resolved_template_identities"⟩
```

## Formal DDL

```sql
CREATE VIEW IF NOT EXISTS canon.v_resolved_template_identities AS
SELECT template.id AS template_id, template.basis AS model_basis,
       json_extract_string(template.template, '$.address') AS address,
       json_extract_string(template.template, '$.scope') AS scope,
       json_extract_string(template.template, '$.formal_language') AS formal_language
FROM canon.mrt_resolved_templates AS template
JOIN canon.mrt_model AS model ON model.basis = template.basis;
```
