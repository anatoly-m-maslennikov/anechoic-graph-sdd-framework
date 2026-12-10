---
atom_family: SPEC
atom_id: AN-S-5210
concern:
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//.Header.Context
  relation: .
  subject: Template := POLICY
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "active"
  version: 1
  updated_at: "2026-11-29T09:29:56.443176+00:00"
---

## Summary

Declare Policy Spec Template

## Semantics

A Policy sets a mandatory rule within its declared Specification or
Realization scope. Its scope and the checks that enforce it are stated
by the Policy or established by its governing Specification.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import SpecAtom

class Policy(SpecAtom):
    node.template = value(fixed='POLICY')
```
