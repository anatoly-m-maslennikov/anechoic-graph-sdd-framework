## Summary

Perspective Axis Manifest

## Meaning

Perspective identifies the view a Node represents.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def perspective_axis : AxisManifest where
  name := "Perspective"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["To Be", "As Is", "Recorded"])
  applies_to := some ["Graph/Node"]

def perspective_parent : ModelRelationFact :=
  axis_instance_parent perspective_axis axis.parent_fact.source
```
