## Summary

IS_APPLIED_BY

## Meaning

Reverse the source and target of `APPLIES`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_applied_by := counterpart_relation "IS_APPLIED_BY" applies

def is_applied_by_parent : ModelRelationFact :=
  relation_instance_parent is_applied_by.source
```
