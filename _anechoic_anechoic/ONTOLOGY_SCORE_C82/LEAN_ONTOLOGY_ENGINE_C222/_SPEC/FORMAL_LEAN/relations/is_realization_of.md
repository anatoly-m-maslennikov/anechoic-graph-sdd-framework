## Summary

is_realization_of

## Meaning

`HAS_REALIZATION <--> is_realization_of` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_realization_of := counterpart_relation "is_realization_of" has_realization
```
