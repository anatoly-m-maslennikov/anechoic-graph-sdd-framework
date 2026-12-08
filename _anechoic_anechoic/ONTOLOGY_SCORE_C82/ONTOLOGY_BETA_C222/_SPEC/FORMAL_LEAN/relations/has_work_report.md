## Summary

HAS_WORK_REPORT

## Meaning

Reverse the source and target of `IS_WORK_REPORT_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_work_report := counterpart_relation "HAS_WORK_REPORT" is_work_report_for

def has_work_report_parent : ModelRelationFact :=
  relation_instance_parent has_work_report.source
```
