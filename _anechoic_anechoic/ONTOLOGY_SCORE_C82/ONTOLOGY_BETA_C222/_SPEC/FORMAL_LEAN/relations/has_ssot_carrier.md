## Summary

HAS_SSOT_CARRIER

## Meaning

Reverse the source and target of `CARRIES_SSOT_FOR`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_ssot_carrier := counterpart_relation "HAS_SSOT_CARRIER" carries_ssot_for

def has_ssot_carrier_parent : ModelRelationFact :=
  relation_instance_parent has_ssot_carrier.source
```
