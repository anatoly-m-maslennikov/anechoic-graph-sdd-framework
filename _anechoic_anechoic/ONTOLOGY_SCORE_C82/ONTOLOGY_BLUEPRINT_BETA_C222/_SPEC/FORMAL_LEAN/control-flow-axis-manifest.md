## Summary

Control Flow Axis Manifest

## Meaning

Control Flow distinguishes declarative and imperative Nodes.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def control_flow_axis : AxisManifest where
  name := "Control Flow"
  axes := { requirement := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["Declarative", "Imperative"])
  applies_to := some ["Graph/Node"]

def control_flow_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ control_flow_axis.name, is_narrower_than, axis_parent.source⟩
```
