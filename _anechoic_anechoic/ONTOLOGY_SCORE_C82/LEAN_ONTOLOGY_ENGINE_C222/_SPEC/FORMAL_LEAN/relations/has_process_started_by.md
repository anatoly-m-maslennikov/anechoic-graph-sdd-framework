## Summary

HAS_PROCESS_STARTED_BY

## Meaning

`STARTS_PROCESS_OF <--> HAS_PROCESS_STARTED_BY` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_process_started_by := counterpart_relation "HAS_PROCESS_STARTED_BY" starts_process_of
```
