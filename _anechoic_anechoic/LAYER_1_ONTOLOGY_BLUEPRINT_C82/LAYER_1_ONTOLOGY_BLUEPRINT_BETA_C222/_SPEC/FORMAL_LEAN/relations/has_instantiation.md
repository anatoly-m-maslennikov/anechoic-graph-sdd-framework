## Summary

has_instantiation

## Meaning

`IS_INSTANTIATION_OF <--> has_instantiation` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def has_instantiation := counterpart_relation "has_instantiation" is_instantiation_of
  (short_notations := [⟨.canonical, "///", .source_then_target⟩])
```
