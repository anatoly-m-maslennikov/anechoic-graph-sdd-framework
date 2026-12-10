## Summary

blocks

## Meaning

`IS_BLOCKED_BY <--> blocks` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def blocks := counterpart_relation "blocks" is_blocked_by
```
