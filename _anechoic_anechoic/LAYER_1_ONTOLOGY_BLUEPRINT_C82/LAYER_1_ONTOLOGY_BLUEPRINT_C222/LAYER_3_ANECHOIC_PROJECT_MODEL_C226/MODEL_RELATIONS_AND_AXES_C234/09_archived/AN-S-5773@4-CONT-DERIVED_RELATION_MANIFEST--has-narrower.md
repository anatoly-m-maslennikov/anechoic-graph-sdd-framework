---
Atom Family: SPEC
Atom ID: AN-S-5773
Concern:
  Subject: has_narrower
  Path: Graph/Relation///IS_NARROWER_THAN
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5773@1
  - AN-S-5773@2
  - AN-S-5773@3
State:
  Status: archived
  Version: 4
---

## Summary

has_narrower

## Meaning

`IS_NARROWER_THAN <--> has_narrower` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5823
def has_narrower := counterpart_relation "has_narrower" is_narrower_than
  (short_notations := [⟨.canonical, "//", .source_then_target⟩])
```
