---
atom_family: SPEC
atom_id: AN-S-4900
concern:
  subject: Design Domain Viewpoint
  path: Model/Graph/Viewpoint/Design Viewpoint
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
  updated_at: "2026-11-26T18:00:26.225315+00:00"
---

## Summary

Declare the DES/DOM Viewpoint

## Semantics

Groups domain workflows, actions, and steps specified as part of a design.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class DesignDomainViewpoint(Viewpoint):
    node.viewpoint_path = value(fixed='DES/DOM')
```
