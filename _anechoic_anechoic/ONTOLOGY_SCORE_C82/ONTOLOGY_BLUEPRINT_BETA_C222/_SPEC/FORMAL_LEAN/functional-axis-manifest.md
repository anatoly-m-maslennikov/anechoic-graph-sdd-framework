## Summary

Functional Axis Manifest

## Meaning

Functional records whether a Relation is functional.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def functional_axis : AxisManifest where
  name := "Functional"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def functional_parent : ModelRelationFact :=
  axis_instance_parent functional_axis axis.parent_fact.source
```
