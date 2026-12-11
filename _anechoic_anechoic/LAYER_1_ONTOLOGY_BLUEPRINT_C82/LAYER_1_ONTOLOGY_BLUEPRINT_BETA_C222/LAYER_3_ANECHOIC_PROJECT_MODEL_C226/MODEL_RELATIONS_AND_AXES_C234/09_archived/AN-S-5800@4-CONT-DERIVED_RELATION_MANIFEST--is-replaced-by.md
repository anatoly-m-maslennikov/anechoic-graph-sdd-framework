---
Atom Family: SPEC
Atom ID: AN-S-5800
Concern:
  Subject: is_replaced_by
  Path: Graph/Relation///IS_REPLACEMENT_FOR
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5800@1
  - AN-S-5800@2
  - AN-S-5800@3
State:
  Status: archived
  Version: 4
---

## Summary

is_replaced_by

## Meaning

`IS_REPLACEMENT_FOR <--> is_replaced_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5801
import Anechoic.Atoms.AN_S_5823
def is_replaced_by := counterpart_relation "is_replaced_by" is_replacement_for
```
