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
  - AN-S-5706@2
State:
  Status: archived
  Version: 3
---

## Summary

Source Domain Axis Manifest

## Meaning

The source of an allowed Relation pair takes one domain from its declared alternatives.
The other endpoint has its own domain in the same pair.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5487
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
def source_domain_axis : AxisManifest where
  name := "Source Domain"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list endpoint_domain_values)
  applies_to := some [EndpointSide.source.axis_subject]

def source_domain_parent : ModelRelationFact :=
  axis_model_parent source_domain_axis axis.parent_fact.source
```
