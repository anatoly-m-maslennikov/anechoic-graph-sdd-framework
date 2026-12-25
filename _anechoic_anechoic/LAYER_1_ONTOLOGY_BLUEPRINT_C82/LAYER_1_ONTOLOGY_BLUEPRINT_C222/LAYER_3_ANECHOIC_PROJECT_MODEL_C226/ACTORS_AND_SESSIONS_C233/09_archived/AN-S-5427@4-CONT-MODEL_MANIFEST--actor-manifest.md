---
Atom Family: SPEC
Atom ID: AN-S-5427
Concern:
  Subject: Actor
  Path: Model
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5427@1
  - AN-S-5427@2
  - AN-S-5427@3
State:
  Status: archived
  Version: 4
---

## Summary

Actor Manifest

## Meaning

An Actor participates in Project work.
It describes who takes part.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5658
import Anechoic.Atoms.AN_S_5660
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
def actor_parent : ModelRelationFact :=
  ⟨"Actor", is_contained_by, anechoic_model.address⟩
```
