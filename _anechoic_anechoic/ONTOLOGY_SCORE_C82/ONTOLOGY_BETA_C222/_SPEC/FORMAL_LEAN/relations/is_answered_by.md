## Summary

IS_ANSWERED_BY

## Meaning

Reverse the source and target of `ANSWERS`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_answered_by := counterpart_relation "IS_ANSWERED_BY" answers

def is_answered_by_parent : ModelRelationFact :=
  relation_instance_parent is_answered_by.source
```
