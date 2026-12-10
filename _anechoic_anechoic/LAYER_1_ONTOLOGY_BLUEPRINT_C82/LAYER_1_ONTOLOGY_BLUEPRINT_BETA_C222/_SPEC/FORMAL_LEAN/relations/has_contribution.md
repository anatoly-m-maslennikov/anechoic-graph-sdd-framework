## Summary

has_contribution

## Meaning

`CONTRIBUTES_TO <--> has_contribution` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_contribution := counterpart_relation "has_contribution" contributes_to
```
