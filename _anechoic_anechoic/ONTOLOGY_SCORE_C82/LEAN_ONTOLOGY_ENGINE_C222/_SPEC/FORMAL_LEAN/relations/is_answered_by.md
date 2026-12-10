## Summary

IS_ANSWERED_BY

## Meaning

`ANSWERS <--> IS_ANSWERED_BY` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_answered_by := counterpart_relation "IS_ANSWERED_BY" answers
```
