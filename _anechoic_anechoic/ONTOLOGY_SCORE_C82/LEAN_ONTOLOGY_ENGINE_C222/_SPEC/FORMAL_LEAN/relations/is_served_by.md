## Summary

is_served_by

## Meaning

`SERVES <--> is_served_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_served_by := counterpart_relation "is_served_by" serves
```
