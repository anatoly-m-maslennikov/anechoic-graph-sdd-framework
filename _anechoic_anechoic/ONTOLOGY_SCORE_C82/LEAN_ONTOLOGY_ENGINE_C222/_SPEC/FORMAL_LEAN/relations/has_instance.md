## Summary

HAS_INSTANCE

## Meaning

`IS_INSTANCE_OF <--> HAS_INSTANCE` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_instance := counterpart_relation "HAS_INSTANCE" is_instance_of
  (short_notations := [⟨.canonical, "$", .source_then_target⟩])
```
