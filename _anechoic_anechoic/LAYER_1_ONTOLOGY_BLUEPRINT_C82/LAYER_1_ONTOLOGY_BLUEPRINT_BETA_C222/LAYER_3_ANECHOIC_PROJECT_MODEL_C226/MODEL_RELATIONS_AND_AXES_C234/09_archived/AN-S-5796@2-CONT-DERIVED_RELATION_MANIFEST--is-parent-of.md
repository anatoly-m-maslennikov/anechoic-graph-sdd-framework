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
State:
  Status: archived
  Version: 2
---

## Summary

is_parent_of

## Meaning

`IS_CHILD_OF <--> is_parent_of` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_parent_of := counterpart_relation "is_parent_of" is_child_of
```
