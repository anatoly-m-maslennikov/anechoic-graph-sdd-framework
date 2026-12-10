## Summary

is_applied_by

## Meaning

`APPLIES <--> is_applied_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_applied_by := counterpart_relation "is_applied_by" applies
```
