---
atom_family: SPEC
atom_id: AN-S-3156
concern:
  subject: "Projection"
  path: "Model/Graph/Node//Artifact//Derived"
  relation: "is_narrower_than"
container:
  component: C45
tier: 1
context:
  template: POLICY
  viewpoint: DES
state:
  status: active
  version: 2
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---
## Summary

Rebuild dependent tables by default

## Claim

### Prose Claim

A Workbench table rebuild includes its dependent tables by default. Build them from the same input state, and publish affected views and graph registration with the rebuilt tables.
