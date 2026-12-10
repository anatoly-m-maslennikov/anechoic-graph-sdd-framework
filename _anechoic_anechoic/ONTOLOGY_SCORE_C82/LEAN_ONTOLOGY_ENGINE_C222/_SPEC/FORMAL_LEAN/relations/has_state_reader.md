## Summary

has_state_reader

## Meaning

`reads_state_owned_by <--> has_state_reader` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_state_reader := counterpart_relation "has_state_reader" reads_state_owned_by
```
