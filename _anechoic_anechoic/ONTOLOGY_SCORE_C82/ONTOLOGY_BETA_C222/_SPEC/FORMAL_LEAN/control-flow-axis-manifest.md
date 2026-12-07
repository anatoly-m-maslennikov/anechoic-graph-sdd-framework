# Control Flow Axis Manifest

## Meaning

Control Flow distinguishes declarative and imperative Nodes.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def control_flow_axis : AxisManifest where
  name := "Control Flow"
  axes := { requirement := .optional, authority := .ssot }
  format := String
  rule := some (.closed_list ["Declarative", "Imperative"])
  applies_to := some ["Graph/Node"]

def control_flow_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ control_flow_axis.name, is_narrower_than, axis_parent.source⟩
```

## Formal Validation

```lean
#guard (axis_manifest_validation.check control_flow_axis).isNone

theorem control_flow_axis_closed_values : control_flow_axis.value.rule = some (.closed_list ["Declarative", "Imperative"]) := rfl
```

```lean
theorem control_flow_axis_assignment_presence : (axis_assignment_validation control_flow_axis).check none := rfl
```
