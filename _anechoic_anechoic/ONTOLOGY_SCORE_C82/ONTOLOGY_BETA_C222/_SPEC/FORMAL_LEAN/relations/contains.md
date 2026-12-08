## Summary

CONTAINS

## Meaning

Reverse the source and target of `IS_CONTAINED_BY`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def contains := counterpart_relation "CONTAINS" is_contained_by
  (short_notations := [⟨.canonical, "/", .source_then_target⟩])

def contains_parent : ModelRelationFact :=
  relation_instance_parent contains.source
```
