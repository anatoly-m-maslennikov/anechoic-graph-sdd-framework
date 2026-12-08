# Authority Axis Manifest

## Meaning

Authority distinguishes SSOT from Derived.
Each Authority assignment holds one value.

## Formal Manifest

```lean
namespace Anechoic.RelationModel

def authority_values : List String := ["SSOT", "Derived"]

end Anechoic.RelationModel
```

```lean
def authority_axis : AxisManifest where
  name := "Authority"
  axes := { requirement := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list authority_values)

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
  change "Mandatory" ≠ "Optional"
  decide
```

```lean
theorem authority_axis_refuses_unknown_value :
    ¬ (axis_assignment_validation authority_axis).check (some "Local") := by
  change "Local" ∉ ["SSOT", "Derived"]
  decide
```
