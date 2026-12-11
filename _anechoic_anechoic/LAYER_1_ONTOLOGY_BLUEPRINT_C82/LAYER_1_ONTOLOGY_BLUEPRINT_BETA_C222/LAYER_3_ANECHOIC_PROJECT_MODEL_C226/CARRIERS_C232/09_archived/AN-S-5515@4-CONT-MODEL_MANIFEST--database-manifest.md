---
Atom Family: SPEC
Atom ID: AN-S-5515
Concern:
  Subject: Database
  Path: Carrier
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5515@1
  - AN-S-5515@2
  - AN-S-5515@3
State:
  Status: archived
  Version: 4
---

## Summary

Database Manifest

## Meaning

A Database stores Database Records.
It gives those records a queryable representation.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5489
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
def database_parent : ModelRelationFact :=
  ⟨"Carrier/Database", is_contained_by, "Carrier"⟩
```
