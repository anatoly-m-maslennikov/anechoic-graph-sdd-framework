---
Atom Family: SPEC
Atom ID: AN-S-5798
Concern:
  Subject: is_realization_of
  Path: Graph/Relation///HAS_REALIZATION
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5798@1
State:
  Status: archived
  Version: 2
---

## Summary

is_realization_of

## Meaning

`HAS_REALIZATION <--> is_realization_of` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_realization_of := counterpart_relation "is_realization_of" has_realization
```
