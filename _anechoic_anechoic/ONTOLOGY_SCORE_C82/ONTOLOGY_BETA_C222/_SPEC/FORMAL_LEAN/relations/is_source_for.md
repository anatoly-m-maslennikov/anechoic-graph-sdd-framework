## Summary

IS_SOURCE_FOR

## Meaning

`IS_DERIVED_FROM <--> IS_SOURCE_FOR` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_source_for := counterpart_relation "IS_SOURCE_FOR" is_derived_from
```
