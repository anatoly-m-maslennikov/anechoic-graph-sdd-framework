## Summary

Authority Axis Manifest

## Meaning

Authority distinguishes SSOT from Derived.
Each Authority assignment holds one value.

## Formal Manifest

```lean
namespace Anechoic.RelationModel

def authority_values : List String := ["SSOT", "Derived"]

end Anechoic.RelationModel

def authority_axis : AxisManifest where
  name := "Authority"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list authority_values)

def authority_parent : ModelRelationFact :=
  axis_instance_parent authority_axis axis.parent_fact.source
```
