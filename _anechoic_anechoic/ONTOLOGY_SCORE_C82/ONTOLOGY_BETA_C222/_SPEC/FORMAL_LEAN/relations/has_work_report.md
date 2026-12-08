## Summary

HAS_WORK_REPORT

## Meaning

`IS_WORK_REPORT_FOR <--> HAS_WORK_REPORT` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_work_report := counterpart_relation "HAS_WORK_REPORT" is_work_report_for
```
