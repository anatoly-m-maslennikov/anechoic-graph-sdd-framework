---
atom_family: SPEC
atom_id: AN-S-5921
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

Expose resolved Relation catalog

## Purpose

Expose the Model compiler's Relation declarations and counterpart metadata
from the committed Model export. Preserve exact declaration payload and
Model basis. Do not infer Relations from Atom instances or treat a declaration
as proof that an instance Relation is admitted.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C213", "canon.v_resolved_relation_catalog"⟩
```

## Formal DDL

```sql
CREATE VIEW IF NOT EXISTS canon.v_resolved_relation_catalog AS
SELECT model.basis AS model_basis,
       json_extract_string(node.value, '$.id') AS relation_id,
       json_extract_string(node.value, '$.label') AS relation_name,
       node.value AS declaration
FROM canon.mrt_model AS model
CROSS JOIN LATERAL json_each(model.model, '$.nodes') AS node
WHERE json_type(node.value, '$.endpoint_pairs') = 'ARRAY';
```
