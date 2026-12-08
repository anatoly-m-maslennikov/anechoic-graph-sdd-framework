## Summary

Axis Requirement Manifest

## Meaning

Requirement classifies an Axis as Mandatory or Optional.
It is an instance of Meta Axis and is itself Mandatory.

## Formal Manifest

```lean
def axis_requirement_values : List String := ["Mandatory", "Optional"]

def axis_requirement : AxisManifest where
  name := "Requirement"
  axes := { requirement := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list axis_requirement_values)
  applies_to := some [axis.parent_fact.source]

def axis_requirement_parent : ModelRelationFact :=
  axis_instance_parent axis_requirement meta_axis.parent_fact.source
```
