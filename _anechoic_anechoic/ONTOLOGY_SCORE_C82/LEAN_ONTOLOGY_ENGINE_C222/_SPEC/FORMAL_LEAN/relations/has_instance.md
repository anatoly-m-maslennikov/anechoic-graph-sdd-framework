## Summary

has_instance

## Meaning

`IS_INSTANCE_OF <--> has_instance` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_instance := counterpart_relation "has_instance" is_instance_of
  (short_notations := [⟨.canonical, "$", .source_then_target⟩])
```
