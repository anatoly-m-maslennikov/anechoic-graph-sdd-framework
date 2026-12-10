---
atom_family: SPEC
atom_id: AN-S-4899
concern:
  subject: DES
  path: Model/Graph/Viewpoint//SPEC
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "archived"
  version: 5
  updated_at: "2026-11-26T18:18:20.869617+00:00"
---

## Summary

Declare the DES Viewpoint

## Semantics

Groups architecture descriptions, design decisions, interfaces, and their rationale.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import SpecificationViewpoint, IOViewpoint, DomainViewpoint

class DesignViewpoint(SpecificationViewpoint):
    node.viewpoint_path = value(fixed='DES')
    node.parts = {
        'IO': IOViewpoint,
        'DOM': DomainViewpoint,
        '=>ONT': DomainViewpoint,
    }
```
