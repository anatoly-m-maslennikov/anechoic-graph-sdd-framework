---
atom_family: SPEC
atom_id: AN-S-5007
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: active
  version: 4
  updated_at: "2026-11-28T15:16:37.698017+00:00"
concern:
  subject: IO
  path: Model/Graph/Viewpoint//SPEC//DES
  relation: is_narrower_than
---

## Summary

Declare the IO Viewpoint

## Semantics

Groups interactions across the Project runtime boundary.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import DesignViewpoint, InboundViewpoint, OutboundViewpoint

class IOViewpoint(DesignViewpoint):
    node.viewpoint_path = value(fixed='IO')
    node.parts = {'INBOUND': InboundViewpoint, 'OUTBOUND': OutboundViewpoint}
```

## Sources

- [ISO/IEC/IEEE 29148:2018 — Requirements engineering](https://www.iso.org/standard/72089.html) covers the specification of interface requirements.
