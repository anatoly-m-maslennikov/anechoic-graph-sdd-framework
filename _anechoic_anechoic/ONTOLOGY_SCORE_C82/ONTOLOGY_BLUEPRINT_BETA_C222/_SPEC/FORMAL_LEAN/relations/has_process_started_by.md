## Summary

has_process_started_by

## Meaning

`starts_process_of <--> has_process_started_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_process_started_by := counterpart_relation "has_process_started_by" starts_process_of
```
