---
Atom Family: SPEC
Atom ID: AN-S-5785
Concern:
  Subject: is_axis_value_for
  Path: Graph/Relation///HAS_AXIS_VALUE
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5785@1
  - AN-S-5785@2
  - AN-S-5785@3
State:
  Status: archived
  Version: 4
---

## Summary

is_axis_value_for

## Meaning

`HAS_AXIS_VALUE <--> is_axis_value_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5767
import Anechoic.Atoms.AN_S_5823
def is_axis_value_for := counterpart_relation "is_axis_value_for" has_axis_value
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])
```
