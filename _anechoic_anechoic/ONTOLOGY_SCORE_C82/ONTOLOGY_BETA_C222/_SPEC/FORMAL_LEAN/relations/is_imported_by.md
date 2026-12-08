## Summary

IS_IMPORTED_BY

## Meaning

Reverse the source and target of `IMPORTS`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_imported_by := counterpart_relation "IS_IMPORTED_BY" imports
```
