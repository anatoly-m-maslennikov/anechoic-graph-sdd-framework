---
Atom Family: SPEC
Atom ID: AN-S-5723
Concern:
  Subject: Target Domain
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
  - AN-S-5723@1
  - AN-S-5723@2
State:
  Status: archived
  Version: 3
---

## Summary

Target Domain Axis Manifest

## Meaning

The target of an allowed Relation pair takes one domain from its declared alternatives.
The other endpoint has its own domain in the same pair.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5487
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5659
import Anechoic.Atoms.AN_S_5694
def target_domain_axis : AxisManifest where
  name := "Target Domain"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list endpoint_domain_values)
  applies_to := some [EndpointSide.target.axis_subject]

def target_domain_parent : ModelRelationFact :=
  axis_model_parent target_domain_axis axis.parent_fact.source
```
