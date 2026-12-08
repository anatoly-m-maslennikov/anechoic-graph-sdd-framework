---
atom_family: SPEC
atom_id: AN-S-5202
concern:
  subject: UI
  path: Model/Graph/Viewpoint//SPEC//DES//IO//INBOUND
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

Declare the UI Viewpoint

## Semantics

Groups the interfaces through which operators interact with the Project
runtime.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import InboundViewpoint, UXViewpoint, VIZViewpoint

class UIViewpoint(InboundViewpoint):
    node.viewpoint_path = value(fixed='IO/INBOUND/UI')
    node.parts = {
        'UX': UXViewpoint,
        'VIZ': VIZViewpoint,
    }
```
