---
Atom Family: SPEC
Atom ID: AN-S-5778
Concern:
  Subject: has_ssot_carrier
  Path: Graph/Relation///CARRIES_SSOT_FOR
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5778@1
  - AN-S-5778@2
  - AN-S-5778@3
State:
  Status: archived
  Version: 4
---

## Summary

has_ssot_carrier

## Meaning

`CARRIES_SSOT_FOR <--> has_ssot_carrier` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5761
import Anechoic.Atoms.AN_S_5823
def has_ssot_carrier := counterpart_relation "has_ssot_carrier" carries_ssot_for
```
