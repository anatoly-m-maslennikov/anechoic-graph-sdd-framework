## Summary

HAS_NARROWER

## Meaning

Reverse the source and target of `IS_NARROWER_THAN`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_narrower := counterpart_relation "HAS_NARROWER" is_narrower_than
  (short_notations := [⟨.canonical, "//", .source_then_target⟩])

def has_narrower_parent : ModelRelationFact :=
  relation_instance_parent has_narrower.source
```
