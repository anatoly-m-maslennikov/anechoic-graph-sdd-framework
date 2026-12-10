## Summary

HAS_CONTRIBUTION

## Meaning

`CONTRIBUTES_TO <--> HAS_CONTRIBUTION` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_contribution := counterpart_relation "HAS_CONTRIBUTION" contributes_to
```
