---
atom_family: SPEC
atom_id: AN-S-5923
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

Expose Structure source and Endpoint owners

## Purpose

Expose checked source placement for Project, Component and Endpoint identities.
The Project and Component identify the owners of their declaration sources;
an Endpoint uses its declared owner. A shared declaration source can have
more than one identity. Include both basis pins and omit Structure on a
superseded Model. Do not discover files or grant access through this view.

## Formal Identity

```lean
import C213

def schemaIdentity : Anechoic.Model.SchemaIdentity := ⟨"C214", "canon.v_structure_source_owners"⟩
```

## Formal DDL

```sql
CREATE VIEW IF NOT EXISTS canon.v_structure_source_owners AS
WITH current_project AS (
    SELECT project.* FROM canon.mrt_project AS project
    JOIN canon.mrt_model AS model ON model.basis = project.model_basis
), entities AS (
    SELECT 'project' AS kind, json_extract_string(identity, '$.id') AS id,
           json_extract_string(identity, '$.id') AS owner_id, identity, model_basis, basis
    FROM current_project
    UNION ALL
    SELECT 'component', component.id, component.id, component.identity, project.model_basis, project.basis
    FROM canon.mrt_components AS component
    JOIN current_project AS project ON project.basis = component.basis
    UNION ALL
    SELECT 'endpoint', endpoint.id, json_extract_string(endpoint.identity, '$.owner'),
           endpoint.identity, project.model_basis, project.basis
    FROM canon.mrt_endpoints AS endpoint
    JOIN current_project AS project ON project.basis = endpoint.basis
)
SELECT kind, id AS identity_id, owner_id, json_extract_string(identity, '$.source') AS source,
       model_basis, basis AS structure_basis
FROM entities;
```
