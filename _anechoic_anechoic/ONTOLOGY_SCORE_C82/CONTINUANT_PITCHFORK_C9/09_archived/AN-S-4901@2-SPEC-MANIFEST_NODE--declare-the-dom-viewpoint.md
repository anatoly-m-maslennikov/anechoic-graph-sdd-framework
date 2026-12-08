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
  version: 2
  updated_at: "2026-11-26T15:54:03.285654+00:00"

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
    node.viewpoint_path = value(fixed='DOM')
```
