---
Atom Family: SPEC
Atom ID: AN-S-5773
Concern:
  Subject: has_narrower
  Path: Graph/Relation///IS_NARROWER_THAN
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5773@1
State:
  Status: archived
  Version: 2
---

## Summary

has_narrower

## Meaning

`IS_NARROWER_THAN <--> has_narrower` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_narrower := counterpart_relation "has_narrower" is_narrower_than
  (short_notations := [⟨.canonical, "//", .source_then_target⟩])
```
