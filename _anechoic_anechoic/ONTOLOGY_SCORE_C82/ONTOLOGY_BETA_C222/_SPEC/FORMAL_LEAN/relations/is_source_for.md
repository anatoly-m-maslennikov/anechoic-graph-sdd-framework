## Summary

IS_SOURCE_FOR

## Meaning

Reverse the source and target of `IS_DERIVED_FROM`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_source_for := counterpart_relation "IS_SOURCE_FOR" is_derived_from

def is_source_for_parent : ModelRelationFact :=
  relation_instance_parent is_source_for.source
```
