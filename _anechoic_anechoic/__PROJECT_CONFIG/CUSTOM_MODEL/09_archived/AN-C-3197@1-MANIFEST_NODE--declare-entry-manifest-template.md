---
atom_family: PROJECT_CONFIG
atom_id: AN-C-3197
concern:
  subject: Template := entry_manifest
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//.Header.Context
  relation: .
structure:
  container:
    component: C00
context:
  template: manifest_node
state:
  status: archived
  version: 1
  updated_at: '2026-12-05T00:27:35.116357+00:00'
---

## Summary

Declare Entry Manifest Template

## Semantics

An Entry Manifest gives a Component one named API Endpoint, API group,
or Seed. Summary is its local name. Purpose briefly explains why the
entry exists. The Lean Identity, Contract declaration, and Solution
declaration define it. The Component references the exact Entry revision.

## Formal Manifest

```python anechoic-edsl
from anechoic.formal_claims import value
from anechoic.model import Component, Viewpoint, Manifest

class EntryManifest(Manifest):
    node.template = value(fixed='entry_manifest')
    node.viewpoint = value(fixed=Viewpoint.SPEC)
    node.container_type = value(fixed=Component)
```
