---
Atom Family: SPEC
Atom ID: AN-S-5784
Concern:
  Subject: is_applied_by
  Path: Graph/Relation///APPLIES
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5784@1
  - AN-S-5784@2
  - AN-S-5784@3
State:
  Status: archived
  Version: 4
---

## Summary

is_applied_by

## Meaning

`APPLIES <--> is_applied_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5758
import Anechoic.Atoms.AN_S_5823
def is_applied_by := counterpart_relation "is_applied_by" applies
```
