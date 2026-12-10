## Summary

is_source_for

## Meaning

`is_derived_from <--> is_source_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_source_for := counterpart_relation "is_source_for" is_derived_from
```
