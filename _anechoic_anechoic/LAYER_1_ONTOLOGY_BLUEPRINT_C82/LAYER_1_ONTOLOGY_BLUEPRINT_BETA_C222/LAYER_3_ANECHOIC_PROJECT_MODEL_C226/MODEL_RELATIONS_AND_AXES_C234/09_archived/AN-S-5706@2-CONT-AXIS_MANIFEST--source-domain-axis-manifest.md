---
Atom Family: SPEC
Atom ID: AN-S-5706
Concern:
  Subject: Source Domain
  Path: Graph/Axis
  Relation: IS_INSTANTIATION_OF
Context:
  Template: axis_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5706@1
State:
  Status: archived
  Version: 2
---

## Summary

Source Domain Axis Manifest

## Meaning

The source of an allowed Relation pair takes one domain from its declared alternatives.
The other endpoint has its own domain in the same pair.

## Formal Manifest

```lean
def source_domain_axis : AxisManifest where
  name := "Source Domain"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list endpoint_domain_values)
  applies_to := some [EndpointSide.source.axis_subject]

def source_domain_parent : ModelRelationFact :=
  axis_model_parent source_domain_axis axis.parent_fact.source
```
