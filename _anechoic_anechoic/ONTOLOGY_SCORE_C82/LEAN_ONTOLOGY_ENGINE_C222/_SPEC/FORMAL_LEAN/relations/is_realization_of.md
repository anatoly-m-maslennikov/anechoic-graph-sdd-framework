## Summary

IS_REALIZATION_OF

## Meaning

`HAS_REALIZATION <--> IS_REALIZATION_OF` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_realization_of := counterpart_relation "IS_REALIZATION_OF" has_realization
```
