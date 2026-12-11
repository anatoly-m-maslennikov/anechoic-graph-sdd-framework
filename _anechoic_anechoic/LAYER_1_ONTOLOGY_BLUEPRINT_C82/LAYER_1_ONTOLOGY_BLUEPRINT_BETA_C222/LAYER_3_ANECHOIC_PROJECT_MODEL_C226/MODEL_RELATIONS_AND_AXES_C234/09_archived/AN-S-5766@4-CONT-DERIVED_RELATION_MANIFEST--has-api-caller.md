---
Atom Family: SPEC
Atom ID: AN-S-5766
Concern:
  Subject: has_api_caller
  Path: Graph/Relation///calls_api_of
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5766@1
  - AN-S-5766@2
  - AN-S-5766@3
State:
  Status: archived
  Version: 4
---

## Summary

has_api_caller

## Meaning

`calls_api_of <--> has_api_caller` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5760
import Anechoic.Atoms.AN_S_5823
def has_api_caller := counterpart_relation "has_api_caller" calls_api_of
```
