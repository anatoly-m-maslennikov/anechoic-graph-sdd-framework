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
  - AN-S-5775@2
  - AN-S-5775@3
State:
  Status: archived
  Version: 4
---

## Summary

has_property

## Meaning

`IS_PROPERTY_OF <--> has_property` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5797
import Anechoic.Atoms.AN_S_5823
def has_property := counterpart_relation "has_property" is_property_of
```
