# IS_AXIS_VALUE_FOR

## Meaning

Reverse the source and target of `HAS_AXIS_VALUE`.
Materialize the inverse facts in the DB.

## Formal Manifest

```lean
def is_axis_value_for := counterpart_relation "IS_AXIS_VALUE_FOR" has_axis_value (axes := [("Functional", "no"), ("Transitive", "no")])
  (short_notations := [⟨.concern_path, "|<", .source_then_target⟩])
```

## Formal Validation

```lean
#guard (relation_manifest_validation.check is_axis_value_for.source).isNone

theorem is_axis_value_for_reverses_endpoint_pairs :
    is_axis_value_for.source.endpoints =
      has_axis_value.endpoints.map (fun pair => ⟨pair.target, pair.source⟩) := rfl

theorem is_axis_value_for_reverses_has_axis_value (facts : RelationFacts) (source target : String) :
    (match is_axis_value_for.source.definition with
      | .derived holds => holds facts source target
      | _ => False) ↔ facts has_axis_value.name target source := Iff.rfl
```
