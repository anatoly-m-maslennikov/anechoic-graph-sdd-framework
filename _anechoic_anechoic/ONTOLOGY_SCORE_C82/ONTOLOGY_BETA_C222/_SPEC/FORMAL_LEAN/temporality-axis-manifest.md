# Temporality Axis Manifest

## Meaning

Temporality distinguishes continuants and occurrents.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def temporality_axis : AxisManifest where
  name := "Temporality"
  axes := { requirement := .optional, authority := .ssot }
  format := String
  rule := some (.closed_list ["Continuant", "Occurrent"])
  applies_to := some ["Graph/Node", "Actor"]

def temporality_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ temporality_axis.name, is_narrower_than, axis_parent.source⟩
```

## Formal Validation

```lean
#guard (axis_manifest_validation.check temporality_axis).isNone

theorem temporality_axis_closed_values : temporality_axis.value.rule = some (.closed_list ["Continuant", "Occurrent"]) := rfl
```

```lean
theorem temporality_axis_assignment_presence : (axis_assignment_validation temporality_axis).check none := rfl
```
