## Summary

has_property

## Meaning

`IS_PROPERTY_OF <--> has_property` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_property := counterpart_relation "has_property" is_property_of
```
