---
Atom Family: SPEC
Atom ID: AN-S-5780
Concern:
  Subject: has_state_writer
  Path: Graph/Relation///writes_state_owned_by
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5780@1
  - AN-S-5780@2
  - AN-S-5780@3
State:
  Status: archived
  Version: 4
---

## Summary

has_state_writer

## Meaning

`writes_state_owned_by <--> has_state_writer` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5812
import Anechoic.Atoms.AN_S_5823
def has_state_writer := counterpart_relation "has_state_writer" writes_state_owned_by
```
