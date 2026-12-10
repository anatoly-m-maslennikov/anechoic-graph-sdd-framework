---
atom_family: SPEC
atom_id: AN-S-4905
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 1
  updated_at: "2026-11-25T12:40:53.388819+00:00"
relations:
  IS_REFERENCE:
  - AN-T-3922@1
---

## Summary

Declare the QA Viewpoint

## Semantics

Groups quality criteria, verification methods, tests, and the evidence used to assess results.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint/Quality Assurance Viewpoint

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class QualityAssuranceViewpoint(Viewpoint):
    viewpoint_path = value(fixed='QA')
```
