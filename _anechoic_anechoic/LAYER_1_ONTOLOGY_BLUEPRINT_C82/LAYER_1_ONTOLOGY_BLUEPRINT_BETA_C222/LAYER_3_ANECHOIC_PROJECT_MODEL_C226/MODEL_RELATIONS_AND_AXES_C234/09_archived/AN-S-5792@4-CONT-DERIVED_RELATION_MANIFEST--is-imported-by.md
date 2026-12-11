---
Atom Family: SPEC
Atom ID: AN-S-5792
Concern:
  Subject: is_imported_by
  Path: Graph/Relation///imports
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5792@1
  - AN-S-5792@2
  - AN-S-5792@3
State:
  Status: archived
  Version: 4
---

## Summary

is_imported_by

## Meaning

`imports <--> is_imported_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5782
import Anechoic.Atoms.AN_S_5823
def is_imported_by := counterpart_relation "is_imported_by" imports
```
