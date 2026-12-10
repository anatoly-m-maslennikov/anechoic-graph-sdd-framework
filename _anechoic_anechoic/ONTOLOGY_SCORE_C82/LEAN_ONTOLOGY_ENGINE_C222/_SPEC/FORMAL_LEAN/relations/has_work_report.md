## Summary

has_work_report

## Meaning

`IS_WORK_REPORT_FOR <--> has_work_report` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_work_report := counterpart_relation "has_work_report" is_work_report_for
```
