## Summary

IS_RECURSIVELY_CONTAINED_BY

## Meaning

`CONTAINS_RECURSIVELY <--> IS_RECURSIVELY_CONTAINED_BY` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_recursively_contained_by := counterpart_relation "IS_RECURSIVELY_CONTAINED_BY" contains_recursively
```
