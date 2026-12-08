## Summary

IS_PARENT_FOR

## Meaning

`IS_CHILD_OF <--> IS_PARENT_FOR` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_parent_for := counterpart_relation "IS_PARENT_FOR" is_child_of
```
