## Summary

BLOCKS

## Meaning

Reverse the source and target of `IS_BLOCKED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def blocks := counterpart_relation "BLOCKS" is_blocked_by

def blocks_parent : ModelRelationFact :=
  relation_instance_parent blocks.source
```
