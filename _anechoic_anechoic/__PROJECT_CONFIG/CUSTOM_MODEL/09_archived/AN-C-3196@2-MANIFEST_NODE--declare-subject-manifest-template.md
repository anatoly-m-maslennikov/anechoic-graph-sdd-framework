---
atom_family: PROJECT_CONFIG
atom_id: AN-C-3196
concern:
  subject: Template := subject_manifest
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content/Atom//Specification//Manifest//.Header.Context
  relation: .
structure:
  container:
    component: C00
context:
  template: manifest_node
state:
  status: archived
  version: 2
  updated_at: "2026-11-27T20:21:46.933024+00:00"
---

## Summary

Declare Subject Manifest Template

## Semantics

A Subject Manifest declares one subject. Its Summary names the subject.
Scope describes the obligations the subject covers. Parent Subject,
when present, names another Subject Manifest by stable Atom ID.
A top-level subject omits Parent Subject. The Container identifies the
owning Component. The authored Viewpoint owns the Subject subtree. Each Parent
Subject must use the same Viewpoint as its children. A broad Viewpoint can cover
Specs in its declared narrower Viewpoint scopes.

Specs, when present, lists the stable IDs directly assigned to this
Subject. Assign each Spec once. Subject parentage and membership grant
no applicability.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Component, Manifest

class SubjectManifest(Manifest):
    node.template = value(fixed='subject_manifest')
    node.tier = value(fixed=2)
    node.container_type = value(fixed=Component)
```
