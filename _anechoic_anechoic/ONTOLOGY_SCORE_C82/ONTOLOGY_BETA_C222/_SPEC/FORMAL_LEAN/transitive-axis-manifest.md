# Transitive Axis Manifest

## Meaning

Transitive records whether a Relation is transitive.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def transitive_axis : AxisManifest where
  name := "Transitive"
  axes := { requirement := .optional, authority := .ssot }
  format := String
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def transitive_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ transitive_axis.name, is_narrower_than, axis_parent.source⟩
```

## Formal Validation

```lean
#guard (axis_manifest_validation.check transitive_axis).isNone

theorem transitive_axis_closed_values : transitive_axis.value.rule = some (.closed_list ["yes", "no"]) := rfl
```

```lean
theorem transitive_axis_assignment_presence : (axis_assignment_validation transitive_axis).check none := rfl
```
