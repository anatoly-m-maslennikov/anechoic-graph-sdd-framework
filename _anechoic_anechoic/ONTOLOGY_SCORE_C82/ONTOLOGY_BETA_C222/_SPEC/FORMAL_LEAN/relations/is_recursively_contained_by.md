## Summary

IS_RECURSIVELY_CONTAINED_BY

## Meaning

Reverse the source and target of `CONTAINS_RECURSIVELY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_recursively_contained_by := counterpart_relation "IS_RECURSIVELY_CONTAINED_BY" contains_recursively

def is_recursively_contained_by_parent : ModelRelationFact :=
  relation_instance_parent is_recursively_contained_by.source
```
