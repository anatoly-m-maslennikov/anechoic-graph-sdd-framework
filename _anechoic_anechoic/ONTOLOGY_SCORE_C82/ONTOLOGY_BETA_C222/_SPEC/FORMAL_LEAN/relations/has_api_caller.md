## Summary

HAS_API_CALLER

## Meaning

Reverse the source and target of `CALLS_API_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_api_caller := counterpart_relation "HAS_API_CALLER" calls_api_of

def has_api_caller_parent : ModelRelationFact :=
  relation_instance_parent has_api_caller.source
```
