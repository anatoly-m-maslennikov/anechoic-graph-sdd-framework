## Summary

IS_REPLACED_BY

## Meaning

Reverse the source and target of `IS_REPLACEMENT_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_replaced_by := counterpart_relation "IS_REPLACED_BY" is_replacement_for

def is_replaced_by_parent : ModelRelationFact :=
  relation_instance_parent is_replaced_by.source
```
