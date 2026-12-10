## Summary

IS_PARENT_OF

## Meaning

`IS_CHILD_OF <--> IS_PARENT_OF` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_parent_of := counterpart_relation "IS_PARENT_OF" is_child_of
```
