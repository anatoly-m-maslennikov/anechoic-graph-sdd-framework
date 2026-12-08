## Summary

HAS_INSTANCE

## Meaning

Reverse the source and target of `IS_INSTANCE_OF`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_instance := counterpart_relation "HAS_INSTANCE" is_instance_of
  (short_notations := [⟨.canonical, "$", .source_then_target⟩])

def has_instance_parent : ModelRelationFact :=
  relation_instance_parent has_instance.source
```
