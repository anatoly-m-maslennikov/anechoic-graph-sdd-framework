---
atom_family: SPEC
atom_id: AN-S-4900
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 1
  updated_at: "2026-11-25T12:40:53.231654+00:00"
relations:
  IS_REFERENCE:
  - AN-T-3922@1
---

## Summary

Declare the DES/DOM Viewpoint

## Semantics

Groups domain workflows, actions, and steps specified as part of a design.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint/Design Viewpoint/Design Domain Viewpoint

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class DesignDomainViewpoint(Viewpoint):
    viewpoint_path = value(fixed='DES/DOM')
```
