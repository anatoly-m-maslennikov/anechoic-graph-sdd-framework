## Summary

is_replaced_by

## Meaning

`IS_REPLACEMENT_FOR <--> is_replaced_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_replaced_by := counterpart_relation "is_replaced_by" is_replacement_for
```
