## Summary

IS_SERVED_BY

## Meaning

`SERVES <--> IS_SERVED_BY` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_served_by := counterpart_relation "IS_SERVED_BY" serves
```
