---
Atom Family: SPEC
Atom ID: AN-S-5796
Concern:
  Subject: is_parent_of
  Path: Graph/Relation///IS_CHILD_OF
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5796@1
  - AN-S-5796@2
  - AN-S-5796@3
State:
  Status: archived
  Version: 4
---

## Summary

is_parent_of

## Meaning

`IS_CHILD_OF <--> is_parent_of` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5787
import Anechoic.Atoms.AN_S_5823
def is_parent_of := counterpart_relation "is_parent_of" is_child_of
```
