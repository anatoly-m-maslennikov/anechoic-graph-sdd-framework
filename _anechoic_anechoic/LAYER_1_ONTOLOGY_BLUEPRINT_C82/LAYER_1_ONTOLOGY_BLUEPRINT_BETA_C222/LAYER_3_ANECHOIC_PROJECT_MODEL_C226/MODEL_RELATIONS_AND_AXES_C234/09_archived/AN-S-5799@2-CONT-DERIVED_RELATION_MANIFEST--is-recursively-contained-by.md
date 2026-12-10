---
Atom Family: SPEC
Atom ID: AN-S-5799
Concern:
  Subject: is_recursively_contained_by
  Path: Graph/Relation///contains_recursively
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5799@1
State:
  Status: archived
  Version: 2
---

## Summary

is_recursively_contained_by

## Meaning

`contains_recursively <--> is_recursively_contained_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_recursively_contained_by := counterpart_relation "is_recursively_contained_by" contains_recursively
```
