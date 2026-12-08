## Summary

HAS_CONTRIBUTION

## Meaning

Reverse the source and target of `CONTRIBUTES_TO`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_contribution := counterpart_relation "HAS_CONTRIBUTION" contributes_to

def has_contribution_parent : ModelRelationFact :=
  relation_instance_parent has_contribution.source
```
