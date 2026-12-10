---
atom_family: SPEC
atom_id: AN-S-4901
concern:
  subject: Domain Viewpoint
  path: Model/Graph/Viewpoint
  relation: is_contained_by
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "archived"
  version: 3
  updated_at: "2026-11-26T18:00:26.176907+00:00"
---

## Summary

Declare the DOM Viewpoint

## Semantics

Groups the definitions and methods for a Domain through its Ontology and Methodology subviewpoints.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class DomainViewpoint(Viewpoint):
    node.viewpoint_path = value(fixed='DOM')
```
