## Summary

has_ssot_carrier

## Meaning

`CARRIES_SSOT_FOR <--> has_ssot_carrier` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_ssot_carrier := counterpart_relation "has_ssot_carrier" carries_ssot_for
```
