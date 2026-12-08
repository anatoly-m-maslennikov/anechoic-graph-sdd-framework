## Summary

HAS_PROPERTY

## Meaning

`IS_PROPERTY_OF <--> HAS_PROPERTY` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_property := counterpart_relation "HAS_PROPERTY" is_property_of
```
