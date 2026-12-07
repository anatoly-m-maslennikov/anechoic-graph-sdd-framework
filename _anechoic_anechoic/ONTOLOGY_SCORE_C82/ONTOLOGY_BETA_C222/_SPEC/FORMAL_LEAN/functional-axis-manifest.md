# Functional Axis Manifest

## Meaning

Functional records whether a Relation is functional.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def functional_axis : AxisManifest where
  name := "Functional"
  axes := { requirement := .optional, authority := .ssot }
  format := String
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def functional_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ functional_axis.name, is_narrower_than, axis_parent.source⟩
```

## Formal Validation

```lean
#guard (axis_manifest_validation.check functional_axis).isNone

theorem functional_axis_closed_values : functional_axis.value.rule = some (.closed_list ["yes", "no"]) := rfl
```

```lean
theorem functional_axis_assignment_presence : (axis_assignment_validation functional_axis).check none := rfl
```
