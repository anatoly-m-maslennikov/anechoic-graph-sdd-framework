## Summary

IS_APPLIED_BY

## Meaning

`APPLIES <--> IS_APPLIED_BY` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_applied_by := counterpart_relation "IS_APPLIED_BY" applies
```
