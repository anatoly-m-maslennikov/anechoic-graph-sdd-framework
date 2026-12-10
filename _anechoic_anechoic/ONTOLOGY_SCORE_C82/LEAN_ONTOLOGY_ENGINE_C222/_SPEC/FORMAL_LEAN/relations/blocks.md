## Summary

BLOCKS

## Meaning

`IS_BLOCKED_BY <--> BLOCKS` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def blocks := counterpart_relation "BLOCKS" is_blocked_by
```
