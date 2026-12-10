## Summary

HAS_NARROWER

## Meaning

`IS_NARROWER_THAN <--> HAS_NARROWER` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_narrower := counterpart_relation "HAS_NARROWER" is_narrower_than
  (short_notations := [⟨.canonical, "//", .source_then_target⟩])
```
