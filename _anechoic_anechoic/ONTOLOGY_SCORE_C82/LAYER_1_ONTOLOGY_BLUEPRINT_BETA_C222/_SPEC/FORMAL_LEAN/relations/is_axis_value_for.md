## Summary

is_axis_value_for

## Meaning

`HAS_AXIS_VALUE <--> is_axis_value_for` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_axis_value_for := counterpart_relation "is_axis_value_for" has_axis_value
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])
```
