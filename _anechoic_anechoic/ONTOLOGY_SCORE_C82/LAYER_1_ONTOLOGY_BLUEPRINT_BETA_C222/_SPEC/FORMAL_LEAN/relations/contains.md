## Summary

contains

## Meaning

`IS_CONTAINED_BY <--> contains` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def contains := counterpart_relation "contains" is_contained_by
  (short_notations := [⟨.canonical, "/", .source_then_target⟩])
```
