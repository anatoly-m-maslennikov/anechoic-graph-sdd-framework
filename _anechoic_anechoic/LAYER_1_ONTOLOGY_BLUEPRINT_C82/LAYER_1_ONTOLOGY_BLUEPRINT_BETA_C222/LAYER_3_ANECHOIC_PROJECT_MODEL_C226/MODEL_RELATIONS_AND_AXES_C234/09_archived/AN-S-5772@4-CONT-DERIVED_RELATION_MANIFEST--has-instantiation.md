---
Atom Family: SPEC
Atom ID: AN-S-5772
Concern:
  Subject: has_instantiation
  Path: Graph/Relation///IS_INSTANTIATION_OF
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5772@1
  - AN-S-5772@2
  - AN-S-5772@3
State:
  Status: archived
  Version: 4
---

## Summary

has_instantiation

## Meaning

`IS_INSTANTIATION_OF <--> has_instantiation` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5794
import Anechoic.Atoms.AN_S_5823
def has_instantiation := counterpart_relation "has_instantiation" is_instantiation_of
  (short_notations := [⟨.canonical, "///", .source_then_target⟩])
```
