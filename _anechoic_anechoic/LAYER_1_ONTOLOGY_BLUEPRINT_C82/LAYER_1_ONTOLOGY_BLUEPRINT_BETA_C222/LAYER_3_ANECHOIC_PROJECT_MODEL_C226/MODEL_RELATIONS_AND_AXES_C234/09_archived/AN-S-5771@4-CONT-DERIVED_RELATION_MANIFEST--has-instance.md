---
Atom Family: SPEC
Atom ID: AN-S-5771
Concern:
  Subject: has_instance
  Path: Graph/Relation///IS_INSTANCE_OF
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5771@1
  - AN-S-5771@2
  - AN-S-5771@3
State:
  Status: archived
  Version: 4
---

## Summary

has_instance

## Meaning

`IS_INSTANCE_OF <--> has_instance` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5793
import Anechoic.Atoms.AN_S_5823
def has_instance := counterpart_relation "has_instance" is_instance_of
  (short_notations := [⟨.canonical, "$", .source_then_target⟩])
```
