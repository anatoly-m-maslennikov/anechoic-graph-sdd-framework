## Summary

Obligatoriness Axis Manifest

## Meaning

Obligatoriness classifies an Axis as Mandatory or Optional.
It is an instance of Meta Axis and is itself Mandatory.

## Formal Manifest

```lean
def axis_obligatoriness_values : List String := ["Mandatory", "Optional"]

def axis_obligatoriness : AxisManifest where
  name := "Obligatoriness"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list axis_obligatoriness_values)
  applies_to := some [axis.parent_fact.source]

def axis_obligatoriness_parent : ModelRelationFact :=
  axis_instance_parent axis_obligatoriness meta_axis.parent_fact.source
```
