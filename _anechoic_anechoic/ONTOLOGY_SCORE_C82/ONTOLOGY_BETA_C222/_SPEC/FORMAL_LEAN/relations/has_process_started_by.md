## Summary

HAS_PROCESS_STARTED_BY

## Meaning

Reverse the source and target of `STARTS_PROCESS_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_process_started_by := counterpart_relation "HAS_PROCESS_STARTED_BY" starts_process_of

def has_process_started_by_parent : ModelRelationFact :=
  relation_instance_parent has_process_started_by.source
```
