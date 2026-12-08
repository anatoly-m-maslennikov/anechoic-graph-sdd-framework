## Summary

IS_REALIZATION_OF

## Meaning

Reverse the source and target of `HAS_REALIZATION`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_realization_of := counterpart_relation "IS_REALIZATION_OF" has_realization

def is_realization_of_parent : ModelRelationFact :=
  relation_instance_parent is_realization_of.source
```
