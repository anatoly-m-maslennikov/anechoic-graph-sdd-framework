---
atom_family: SPEC
atom_id: AN-S-5203
concern:
  subject: UX
  path: Model/Graph/Viewpoint//SPEC//DES//IO//INBOUND//UI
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

Declare the UX Viewpoint

## Semantics

Groups operator interaction, navigation, and feedback through the UI.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import UIViewpoint

class UXViewpoint(UIViewpoint):
    node.viewpoint_path = value(fixed='IO/INBOUND/UI/UX')
```
