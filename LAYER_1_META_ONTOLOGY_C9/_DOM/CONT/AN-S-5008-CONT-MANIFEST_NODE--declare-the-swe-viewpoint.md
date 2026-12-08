---
atom_family: SPEC
atom_id: AN-S-5008
container:
  component: C9
tier: 2
context:
  template: manifest_node
  viewpoint: DOM/CONT
state:
  status: active
  version: 2
  updated_at: '2026-11-26T18:18:17.071599+00:00'
concern:
  subject: SWE
  path: Model/Graph/Viewpoint//SPEC
  relation: is_narrower_than
---

## Summary

Declare the SWE Viewpoint

## Semantics

Groups software development, quality assurance, and operations.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import SpecificationViewpoint, SoftwareDevelopmentViewpoint, QualityAssuranceViewpoint, DevOpsViewpoint

class SoftwareEngineeringViewpoint(SpecificationViewpoint):
    node.viewpoint_path = value(fixed='SWE')
    node.parts = {
        'SWD': SoftwareDevelopmentViewpoint,
        'QA': QualityAssuranceViewpoint,
        'DevOps': DevOpsViewpoint,
    }
```

## Sources

- [ISO/IEC/IEEE 12207:2026 — Software life cycle processes](https://www.iso.org/standard/90219.html)
