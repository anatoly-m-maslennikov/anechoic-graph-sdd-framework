## Summary

HAS_STATE_READER

## Meaning

`READS_STATE_OWNED_BY <--> HAS_STATE_READER` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_state_reader := counterpart_relation "HAS_STATE_READER" reads_state_owned_by
```
