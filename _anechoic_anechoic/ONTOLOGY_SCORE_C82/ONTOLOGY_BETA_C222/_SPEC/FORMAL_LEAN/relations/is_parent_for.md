## Summary

IS_PARENT_FOR

## Meaning

Reverse the source and target of `IS_CHILD_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_parent_for := counterpart_relation "IS_PARENT_FOR" is_child_of

def is_parent_for_parent : ModelRelationFact :=
  relation_instance_parent is_parent_for.source
```
