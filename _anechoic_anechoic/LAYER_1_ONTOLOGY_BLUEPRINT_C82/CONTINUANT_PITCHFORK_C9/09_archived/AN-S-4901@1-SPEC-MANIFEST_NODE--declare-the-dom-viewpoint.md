---
atom_family: SPEC
atom_id: AN-S-4901
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 1
  updated_at: "2026-11-25T12:40:53.287271+00:00"
relations:
  IS_REFERENCE:
  - AN-T-3922@1
---

## Summary

Declare the DOM Viewpoint

## Semantics

Groups the definitions and methods for a Domain through its Ontology and Methodology subviewpoints.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint/Domain Viewpoint

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class DomainViewpoint(Viewpoint):
    viewpoint_path = value(fixed='DOM')
```
