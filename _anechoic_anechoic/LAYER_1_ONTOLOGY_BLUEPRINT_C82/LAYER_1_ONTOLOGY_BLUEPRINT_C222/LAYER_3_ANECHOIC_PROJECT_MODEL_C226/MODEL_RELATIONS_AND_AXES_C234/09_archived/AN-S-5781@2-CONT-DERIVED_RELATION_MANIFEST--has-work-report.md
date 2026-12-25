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
State:
  Status: archived
  Version: 2
---

## Summary

has_work_report

## Meaning

`IS_WORK_REPORT_FOR <--> has_work_report` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_work_report := counterpart_relation "has_work_report" is_work_report_for
```
