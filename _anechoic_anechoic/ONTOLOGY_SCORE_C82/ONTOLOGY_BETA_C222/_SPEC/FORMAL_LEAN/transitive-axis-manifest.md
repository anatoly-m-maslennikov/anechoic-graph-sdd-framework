## Summary

Transitive Axis Manifest

## Meaning

Transitive records whether a Relation is transitive.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def transitive_axis : AxisManifest where
  name := "Transitive"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def transitive_parent : ModelRelationFact :=
  axis_instance_parent transitive_axis axis.parent_fact.source
```
