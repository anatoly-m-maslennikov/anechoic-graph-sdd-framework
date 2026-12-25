---
atom_family: SPEC
atom_id: AN-S-5922
container:
  component: C214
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

Expose Component ancestry

## Purpose

Expose the checked ancestry of each Component up to and including the Project
root, with direct parent distance one. Include the Model and Structure bases
and omit Structure rows built on a superseded Model. Do not infer ancestry
from directory layout or use it as grant evidence.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C214", "canon.v_component_ancestry"⟩
```

## Formal DDL

```sql
CREATE VIEW IF NOT EXISTS canon.v_component_ancestry AS
WITH RECURSIVE components AS (
    SELECT component.id, json_extract_string(component.identity, '$.parent') AS parent,
           project.model_basis, project.basis AS structure_basis
    FROM canon.mrt_components AS component
    JOIN canon.mrt_project AS project ON project.basis = component.basis
    JOIN canon.mrt_model AS model ON model.basis = project.model_basis
), ancestors(component_id, ancestor_id, distance, model_basis, structure_basis) AS (
    SELECT id, parent, 1, model_basis, structure_basis FROM components
    UNION ALL
    SELECT ancestors.component_id, components.parent, ancestors.distance + 1,
           ancestors.model_basis, ancestors.structure_basis
    FROM ancestors JOIN components ON components.id = ancestors.ancestor_id
      AND components.structure_basis = ancestors.structure_basis
)
SELECT component_id, ancestor_id, distance, model_basis, structure_basis FROM ancestors;
```
