---
Atom Family: SPEC
Atom ID: AN-S-5432
Concern:
  Subject: API Endpoint
  Path: Component
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5432@1
  - AN-S-5432@2
  - AN-S-5432@3
State:
  Status: archived
  Version: 4
---

## Summary

API Endpoint

## Meaning

An API Endpoint is a narrower type of Component. It is a named operation owned by a Component.
The Endpoint Manifest declares its ID, parameters, output, Contract, and Solution.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5500
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def api_endpoint_parent : ModelRelationFact :=
  ⟨"API Endpoint", is_narrower_than, component.ref.name⟩
```
