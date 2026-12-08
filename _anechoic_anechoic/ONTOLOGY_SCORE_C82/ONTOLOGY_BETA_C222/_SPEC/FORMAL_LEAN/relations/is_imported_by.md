## Summary

IS_IMPORTED_BY

## Meaning

Reverse the source and target of `IMPORTS`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_imported_by := counterpart_relation "IS_IMPORTED_BY" imports

def is_imported_by_parent : ModelRelationFact :=
  relation_instance_parent is_imported_by.source
```
