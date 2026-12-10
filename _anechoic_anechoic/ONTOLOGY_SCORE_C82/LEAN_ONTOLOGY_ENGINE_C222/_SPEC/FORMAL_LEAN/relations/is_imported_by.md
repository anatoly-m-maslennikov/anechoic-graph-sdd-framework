## Summary

IS_IMPORTED_BY

## Meaning

`IMPORTS <--> IS_IMPORTED_BY` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_imported_by := counterpart_relation "IS_IMPORTED_BY" imports
```
