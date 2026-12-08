## Summary

IS_AXIS_VALUE_FOR

## Meaning

Reverse the source and target of `HAS_AXIS_VALUE`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_axis_value_for := counterpart_relation "IS_AXIS_VALUE_FOR" has_axis_value
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])

def is_axis_value_for_parent : ModelRelationFact :=
  relation_instance_parent is_axis_value_for.source
```
