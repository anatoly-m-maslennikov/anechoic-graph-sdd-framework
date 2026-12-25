---
Atom Family: SPEC
Atom ID: AN-S-5489
Concern:
  Subject: Carrier
  Path: Model
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5489@1
  - AN-S-5489@2
  - AN-S-5489@3
State:
  Status: archived
  Version: 4
---

## Summary

Carrier Manifest

## Meaning

A Carrier holds or represents an entity.
The representation and the entity each have their own identity.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5658
import Anechoic.Atoms.AN_S_5660
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
def carrier_parent : ModelRelationFact :=
  ⟨"Carrier", is_contained_by, anechoic_model.address⟩
```
