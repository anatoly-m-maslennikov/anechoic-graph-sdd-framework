# Authority Axis Manifest

## Meaning

Authority distinguishes SSOT from Derived.
Each Authority assignment holds one value.

## Formal Manifest

```lean
def authority_axis : AxisManifest where
  name := "Authority"
  axes := { requirement := .mandatory, authority := .ssot }
  format := String
  rule := some (.closed_list ["SSOT", "Derived"])

def authority_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ authority_axis.name, is_narrower_than, axis_parent.source⟩
```

## Formal Validation

```lean
#guard (axis_manifest_validation.check authority_axis).isNone

theorem authority_axis_closed_values : authority_axis.value.rule = some (.closed_list ["SSOT", "Derived"]) := rfl
```

```lean
theorem authority_axis_assignment_presence : ¬ (axis_assignment_validation authority_axis).check none := by
  change AxisRequirement.mandatory ≠ AxisRequirement.optional
  decide
```

```lean
theorem authority_axis_refuses_unknown_value :
    ¬ (axis_assignment_validation authority_axis).check (some "Local") := by
  change "Local" ∉ ["SSOT", "Derived"]
  decide
```
