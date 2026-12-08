## Summary

HAS_API_CALLER

## Meaning

`CALLS_API_OF <--> HAS_API_CALLER` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_api_caller := counterpart_relation "HAS_API_CALLER" calls_api_of
```
