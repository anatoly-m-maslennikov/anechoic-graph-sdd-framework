## Summary

HAS_STATE_WRITER

## Meaning

Reverse the source and target of `WRITES_STATE_OWNED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_state_writer := counterpart_relation "HAS_STATE_WRITER" writes_state_owned_by

def has_state_writer_parent : ModelRelationFact :=
  relation_instance_parent has_state_writer.source
```
