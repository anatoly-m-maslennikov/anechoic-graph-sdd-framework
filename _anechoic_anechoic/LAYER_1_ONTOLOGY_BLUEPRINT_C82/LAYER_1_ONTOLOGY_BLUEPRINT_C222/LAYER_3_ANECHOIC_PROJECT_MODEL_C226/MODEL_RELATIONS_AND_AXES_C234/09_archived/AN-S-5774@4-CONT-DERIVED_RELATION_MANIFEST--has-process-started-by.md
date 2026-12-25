---
Atom Family: SPEC
Atom ID: AN-S-5774
Concern:
  Subject: has_process_started_by
  Path: Graph/Relation///starts_process_of
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5774@1
  - AN-S-5774@2
  - AN-S-5774@3
State:
  Status: archived
  Version: 4
---

## Summary

has_process_started_by

## Meaning

`starts_process_of <--> has_process_started_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5811
import Anechoic.Atoms.AN_S_5823
def has_process_started_by := counterpart_relation "has_process_started_by" starts_process_of
```
