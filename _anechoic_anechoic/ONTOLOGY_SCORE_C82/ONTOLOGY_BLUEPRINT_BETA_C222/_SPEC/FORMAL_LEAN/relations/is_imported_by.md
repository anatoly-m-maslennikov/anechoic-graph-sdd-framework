## Summary

is_imported_by

## Meaning

`imports <--> is_imported_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_imported_by := counterpart_relation "is_imported_by" imports
```
