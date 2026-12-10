## Summary

IS_REPLACED_BY

## Meaning

`IS_REPLACEMENT_FOR <--> IS_REPLACED_BY` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_replaced_by := counterpart_relation "IS_REPLACED_BY" is_replacement_for
```
