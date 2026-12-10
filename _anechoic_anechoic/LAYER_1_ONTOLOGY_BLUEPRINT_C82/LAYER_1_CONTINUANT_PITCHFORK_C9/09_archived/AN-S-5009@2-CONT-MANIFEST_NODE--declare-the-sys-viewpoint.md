---
atom_family: SPEC
atom_id: AN-S-5009
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: "archived"
  version: 2
  updated_at: "2026-11-26T18:18:20.934142+00:00"
concern:
  subject: SYS
  path: Model/Graph/Viewpoint//SPEC
  relation: is_narrower_than
---

## Summary

Declare the SYS Viewpoint

## Semantics

Groups the Domain and engineering concerns of a system.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import SpecificationViewpoint, SoftwareEngineeringViewpoint, DomainViewpoint

class SystemViewpoint(SpecificationViewpoint):
    node.viewpoint_path = value(fixed='SYS')
    node.parts = {
        '=>SWE': SoftwareEngineeringViewpoint,
        '=>DOM': DomainViewpoint,
    }
```
