## Summary

IS_AXIS_VALUE_FOR

## Meaning

Reverse the source and target of `HAS_AXIS_VALUE`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_axis_value_for := counterpart_relation "IS_AXIS_VALUE_FOR" has_axis_value (axes := [("Functional", "no"), ("Transitive", "no")])
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])
```
