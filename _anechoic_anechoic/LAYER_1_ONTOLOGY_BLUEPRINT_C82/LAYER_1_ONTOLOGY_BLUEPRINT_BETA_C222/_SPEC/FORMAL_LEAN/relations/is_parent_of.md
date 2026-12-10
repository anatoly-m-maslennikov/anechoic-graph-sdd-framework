## Summary

is_parent_of

## Meaning

`IS_CHILD_OF <--> is_parent_of` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_parent_of := counterpart_relation "is_parent_of" is_child_of
```
