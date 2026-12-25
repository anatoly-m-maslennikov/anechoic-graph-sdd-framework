---
Atom Family: SPEC
Atom ID: AN-S-5516
Concern:
  Subject: Database Record
  Path: Carrier/Database
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5516@1
  - AN-S-5516@2
  - AN-S-5516@3
State:
  Status: archived
  Version: 4
---

## Summary

Database Record Manifest

## Meaning

A Database Record represents one stored item.
The Database provides its storage and retrieval.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5515
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
def database_record_parent : ModelRelationFact :=
  ⟨"Carrier/Database/Database Record", is_contained_by, "Carrier/Database"⟩
```
