---
Atom Family: SPEC
Atom ID: AN-S-5777
Concern:
  Subject: has_solution
  Path: Graph/Relation///IS_SOLUTION_FOR
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5777@1
State:
  Status: archived
  Version: 2
---

## Summary

has_solution

## Meaning

`IS_SOLUTION_FOR <--> has_solution` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_solution := counterpart_relation "has_solution" is_solution_for
```
