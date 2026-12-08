## Summary

HAS_SSOT_CARRIER

## Meaning

`CARRIES_SSOT_FOR <--> HAS_SSOT_CARRIER` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_ssot_carrier := counterpart_relation "HAS_SSOT_CARRIER" carries_ssot_for
```
