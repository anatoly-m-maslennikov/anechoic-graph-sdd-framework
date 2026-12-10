---
atom_family: SPEC
atom_id: AN-S-4902
container:
  component: C9
tier: 2
context:
  viewpoint: SPEC
  template: manifest_node
state:
  status: "archived"
  version: 1
  updated_at: "2026-11-25T12:40:53.307769+00:00"
relations:
  IS_REFERENCE:
  - AN-T-3922@1
---

## Summary

Declare the DOM/ONT Viewpoint

## Semantics

Defines the kinds of entities in a Domain, their relationships, and the rules that hold for them.

## Claim scope

MODEL//ANECHOIC <+ Graph/Viewpoint/Domain Viewpoint/Ontology Viewpoint

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.formal_claims import value
from anechoic.model import Viewpoint

class OntologyViewpoint(Viewpoint):
    viewpoint_path = value(fixed='DOM/ONT')
    control_flow = value(fixed='Declarative')
```
