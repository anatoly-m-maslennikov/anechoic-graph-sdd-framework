## Summary

is_recursively_contained_by

## Meaning

`contains_recursively <--> is_recursively_contained_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_recursively_contained_by := counterpart_relation "is_recursively_contained_by" contains_recursively
```
