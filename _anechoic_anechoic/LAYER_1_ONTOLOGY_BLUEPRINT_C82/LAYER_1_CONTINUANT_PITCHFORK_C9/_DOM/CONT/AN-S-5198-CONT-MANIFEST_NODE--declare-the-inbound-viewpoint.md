---
atom_family: SPEC
atom_id: AN-S-5198
concern:
  subject: INBOUND
  path: Model/Graph/Viewpoint//SPEC//DES//IO
  relation: is_narrower_than
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: active
  version: 1
  updated_at: "2026-11-28T15:16:37.698017+00:00"
---

## Summary

Declare the Inbound Viewpoint

## Semantics

Groups interactions initiated from outside the Project runtime and data
received across its boundary.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import IOViewpoint, PublicAPIViewpoint, UIViewpoint, InboundDTAViewpoint

class InboundViewpoint(IOViewpoint):
    node.viewpoint_path = value(fixed='IO/INBOUND')
    node.parts = {
        'PUBLIC_API': PublicAPIViewpoint,
        'UI': UIViewpoint,
        'DTA': InboundDTAViewpoint,
    }
```
