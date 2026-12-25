---
Atom Family: SPEC
Atom ID: AN-S-5775
Concern:
  Subject: has_property
  Path: Graph/Relation///IS_PROPERTY_OF
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5775@1
State:
  Status: archived
  Version: 2
---

## Summary

has_property

## Meaning

`IS_PROPERTY_OF <--> has_property` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_property := counterpart_relation "has_property" is_property_of
```
