## Summary

Functional Axis Manifest

## Meaning

Functional records whether a Relation is functional.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def functional_axis : AxisManifest where
  name := "Functional"
  axes := { requirement := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def functional_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ functional_axis.name, is_narrower_than, axis_parent.source⟩
```
