---
Atom Family: SPEC
Atom ID: AN-S-5781
Concern:
  Subject: has_work_report
  Path: Graph/Relation///IS_WORK_REPORT_FOR
  Relation: IS_COUNTERPART_OF
Context:
  Template: derived_relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5781@1
  - AN-S-5781@2
  - AN-S-5781@3
State:
  Status: archived
  Version: 4
---

## Summary

has_work_report

## Meaning

`IS_WORK_REPORT_FOR <--> has_work_report` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5807
import Anechoic.Atoms.AN_S_5823
def has_work_report := counterpart_relation "has_work_report" is_work_report_for
```
