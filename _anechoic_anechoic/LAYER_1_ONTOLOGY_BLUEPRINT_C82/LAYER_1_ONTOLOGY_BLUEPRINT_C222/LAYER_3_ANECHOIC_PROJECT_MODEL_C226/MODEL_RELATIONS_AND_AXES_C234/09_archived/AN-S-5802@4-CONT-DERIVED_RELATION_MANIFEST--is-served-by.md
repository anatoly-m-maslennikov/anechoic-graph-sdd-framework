---
Atom Family: SPEC
Atom ID: AN-S-5802
Concern:
  Subject: is_served_by
  Path: Graph/Relation///SERVES
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5802@1
  - AN-S-5802@2
  - AN-S-5802@3
State:
  Status: archived
  Version: 4
---

## Summary

is_served_by

## Meaning

`SERVES <--> is_served_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5810
import Anechoic.Atoms.AN_S_5823
def is_served_by := counterpart_relation "is_served_by" serves
```
