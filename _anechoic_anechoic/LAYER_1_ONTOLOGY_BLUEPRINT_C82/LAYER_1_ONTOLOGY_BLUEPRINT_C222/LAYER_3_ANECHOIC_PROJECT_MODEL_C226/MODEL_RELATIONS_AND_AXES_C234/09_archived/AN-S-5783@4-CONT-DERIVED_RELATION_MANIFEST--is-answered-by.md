---
Atom Family: SPEC
Atom ID: AN-S-5783
Concern:
  Subject: is_answered_by
  Path: Graph/Relation///ANSWERS
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5783@1
  - AN-S-5783@2
  - AN-S-5783@3
State:
  Status: archived
  Version: 4
---

## Summary

is_answered_by

## Meaning

`ANSWERS <--> is_answered_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5757
import Anechoic.Atoms.AN_S_5823
def is_answered_by := counterpart_relation "is_answered_by" answers
```
