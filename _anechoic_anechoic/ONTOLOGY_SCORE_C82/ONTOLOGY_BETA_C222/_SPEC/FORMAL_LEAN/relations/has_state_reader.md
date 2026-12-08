## Summary

HAS_STATE_READER

## Meaning

Reverse the source and target of `READS_STATE_OWNED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_state_reader := counterpart_relation "HAS_STATE_READER" reads_state_owned_by
```
