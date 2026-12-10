## Summary

has_api_caller

## Meaning

`calls_api_of <--> has_api_caller` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_api_caller := counterpart_relation "has_api_caller" calls_api_of
```
