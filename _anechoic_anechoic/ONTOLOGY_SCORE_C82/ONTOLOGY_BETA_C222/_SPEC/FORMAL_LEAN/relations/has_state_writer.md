## Summary

HAS_STATE_WRITER

## Meaning

`WRITES_STATE_OWNED_BY <--> HAS_STATE_WRITER` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_state_writer := counterpart_relation "HAS_STATE_WRITER" writes_state_owned_by
```
