## Summary

Axis Requirement Manifest

## Meaning

Requirement classifies an Axis as Mandatory or Optional.
Requirement itself is Mandatory.

## Formal Manifest

```lean
def axis_requirement_values : List String := ["Mandatory", "Optional"]

def axis_requirement : AxisManifest where
  name := "Requirement"
  axes := { requirement := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list axis_requirement_values)
  applies_to := some [axis_parent.source]

def axis_requirement_parent : ModelRelationFact :=
  ⟨meta_axis.parent_fact.source ++ "//" ++ axis_requirement.name, is_narrower_than, meta_axis.parent_fact.source⟩
```
