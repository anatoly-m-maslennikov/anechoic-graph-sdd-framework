---
Atom Family: SPEC
Atom ID: AN-S-5763
Concern:
  Subject: contains
  Path: Graph/Relation///IS_CONTAINED_BY
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5763@1
  - AN-S-5763@2
  - AN-S-5763@3
State:
  Status: archived
  Version: 4
---

## Summary

contains

## Meaning

`IS_CONTAINED_BY <--> contains` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5823
def contains := counterpart_relation "contains" is_contained_by
  (short_notations := [⟨.canonical, "/", .source_then_target⟩])
```
