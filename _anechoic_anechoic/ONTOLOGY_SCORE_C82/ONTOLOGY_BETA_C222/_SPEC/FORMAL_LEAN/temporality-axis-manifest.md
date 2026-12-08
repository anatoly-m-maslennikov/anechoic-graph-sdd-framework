## Summary

Temporality Axis Manifest

## Meaning

Temporality distinguishes continuants and occurrents.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def temporality_axis : AxisManifest where
  name := "Temporality"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["Continuant", "Occurrent"])
  applies_to := some ["Graph/Node", "Actor"]

def temporality_parent : ModelRelationFact :=
  axis_instance_parent temporality_axis axis.parent_fact.source
```
