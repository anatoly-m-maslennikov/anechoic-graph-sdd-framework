## Summary

HAS_PROPERTY

## Meaning

Reverse the source and target of `IS_PROPERTY_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_property := counterpart_relation "HAS_PROPERTY" is_property_of

def has_property_parent : ModelRelationFact :=
  relation_instance_parent has_property.source
```
