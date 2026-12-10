## Summary

is_answered_by

## Meaning

`ANSWERS <--> is_answered_by` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_answered_by := counterpart_relation "is_answered_by" answers
```
