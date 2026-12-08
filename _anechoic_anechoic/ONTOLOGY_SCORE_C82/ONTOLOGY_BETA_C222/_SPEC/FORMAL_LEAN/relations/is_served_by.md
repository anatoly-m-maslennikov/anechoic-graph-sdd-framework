## Summary

IS_SERVED_BY

## Meaning

Reverse the source and target of `SERVES`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_served_by := counterpart_relation "IS_SERVED_BY" serves

def is_served_by_parent : ModelRelationFact :=
  relation_instance_parent is_served_by.source
```
