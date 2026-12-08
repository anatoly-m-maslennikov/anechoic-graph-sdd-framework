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
  axes := { requirement := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list authority_values)

def authority_parent : ModelRelationFact :=
  ⟨"Graph/Axis//" ++ authority_axis.name, is_narrower_than, axis_parent.source⟩
```
