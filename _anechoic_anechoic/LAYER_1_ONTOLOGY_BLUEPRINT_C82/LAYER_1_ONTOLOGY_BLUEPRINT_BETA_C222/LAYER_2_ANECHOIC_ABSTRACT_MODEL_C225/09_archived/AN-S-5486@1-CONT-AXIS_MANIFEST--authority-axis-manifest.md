---
Atom Family: SPEC
Atom ID: AN-S-5486
Concern:
  Subject: Authority
  Path: Graph/Axis
  Relation: IS_INSTANTIATION_OF
Context:
  Template: axis_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
State:
  Status: archived
  Version: 1
---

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
  axis_model_parent authority_axis axis.parent_fact.source
```
