## Summary

has_state_writer

## Meaning

`writes_state_owned_by <--> has_state_writer` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_state_writer := counterpart_relation "has_state_writer" writes_state_owned_by
```
