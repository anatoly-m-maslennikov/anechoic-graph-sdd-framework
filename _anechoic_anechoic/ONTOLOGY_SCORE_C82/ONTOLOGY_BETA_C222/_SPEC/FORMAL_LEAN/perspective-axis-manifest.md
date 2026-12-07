# Perspective Axis Manifest

## Meaning

Perspective identifies the view a Node represents.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def perspective_axis : AxisManifest where
  name := "Perspective"
  axes := { requirement := .optional, authority := .ssot }
  format := String
  rule := some (.closed_list ["To Be", "As Is", "Recorded"])
  applies_to := some ["Graph/Node"]

def perspective_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ perspective_axis.name, is_narrower_than, axis_parent.source⟩
```

## Formal Validation

```lean
#guard (axis_manifest_validation.check perspective_axis).isNone

theorem perspective_axis_closed_values : perspective_axis.value.rule = some (.closed_list ["To Be", "As Is", "Recorded"]) := rfl
```

```lean
theorem perspective_axis_assignment_presence : (axis_assignment_validation perspective_axis).check none := rfl
```
