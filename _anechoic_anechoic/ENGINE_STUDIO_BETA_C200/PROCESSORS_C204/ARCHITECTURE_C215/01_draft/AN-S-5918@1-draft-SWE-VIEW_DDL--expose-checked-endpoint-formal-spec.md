---
atom_family: SPEC
atom_id: AN-S-5918
container:
  component: C215
tier: 2
context:
  template: view_ddl
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-24T11:23:18Z'
---

## Summary

Expose checked Endpoint Formal Spec

## Purpose

Expose the checked Endpoint Contract, declared imports and declared peer access
from C215's committed output on the current Model and Structure bases. Do not
show stale publications during a basis handoff. The declaration lists retain
compiler order and are not a grant or a list of referenced calls. Install under
C215's issued schema grant and read through a Project-scoped read-only handle.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C215", "canon.v_checked_endpoint_spec"⟩
```

## Formal DDL

```sql
CREATE VIEW IF NOT EXISTS canon.v_checked_endpoint_spec AS
SELECT spec.endpoint_id, spec.model_basis, spec.structure_basis,
       json_extract_string(spec.spec, '$.formal_contract') AS formal_contract,
       json_extract(spec.spec, '$.declared_imports') AS declared_imports,
       json_extract(spec.spec, '$.declared_peer_access') AS declared_peer_access
FROM canon.mrt_formal_spec AS spec
WHERE EXISTS (
    SELECT 1 FROM canon.mrt_model AS model
    WHERE model.basis = spec.model_basis
) AND EXISTS (
    SELECT 1 FROM canon.mrt_project AS project
    JOIN canon.mrt_endpoints AS endpoint ON endpoint.basis = project.basis
    WHERE project.basis = spec.structure_basis
      AND project.model_basis = spec.model_basis
      AND endpoint.id = spec.endpoint_id
);
```
