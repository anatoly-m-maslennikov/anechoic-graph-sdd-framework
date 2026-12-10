## Summary

IS_AXIS_VALUE_FOR

## Meaning

`HAS_AXIS_VALUE <--> IS_AXIS_VALUE_FOR` names the same Relation in opposite directions.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_axis_value_for := counterpart_relation "IS_AXIS_VALUE_FOR" has_axis_value
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])
```
