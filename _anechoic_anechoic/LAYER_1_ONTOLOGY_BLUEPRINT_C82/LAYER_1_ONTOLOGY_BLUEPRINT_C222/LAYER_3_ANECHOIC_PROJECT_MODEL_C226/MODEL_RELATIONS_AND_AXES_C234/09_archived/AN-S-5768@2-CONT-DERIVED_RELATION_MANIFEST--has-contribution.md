---
Atom Family: SPEC
Atom ID: AN-S-5768
Concern:
  Subject: has_contribution
  Path: Graph/Relation///CONTRIBUTES_TO
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5768@1
State:
  Status: archived
  Version: 2
---

## Summary

has_contribution

## Meaning

`CONTRIBUTES_TO <--> has_contribution` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_contribution := counterpart_relation "has_contribution" contributes_to
```
