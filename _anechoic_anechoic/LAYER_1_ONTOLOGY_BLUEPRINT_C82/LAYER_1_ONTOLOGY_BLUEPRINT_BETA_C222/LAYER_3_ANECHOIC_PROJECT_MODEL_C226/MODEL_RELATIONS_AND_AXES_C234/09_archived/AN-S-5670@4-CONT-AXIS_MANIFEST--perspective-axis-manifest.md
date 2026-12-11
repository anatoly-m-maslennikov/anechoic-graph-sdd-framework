---
Atom Family: SPEC
Atom ID: AN-S-5670
Concern:
  Subject: Perspective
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
  - AN-S-5670@1
  - AN-S-5670@2
  - AN-S-5670@3
State:
  Status: archived
  Version: 4
---

## Summary

Perspective Axis Manifest

## Meaning

Perspective identifies the view a Node represents.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5825
def perspective_axis : AxisManifest where
  name := "Perspective"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["To Be", "As Is", "Recorded"])
  applies_to := some ["Graph/Node"]

def perspective_parent : ModelRelationFact :=
  axis_model_parent perspective_axis axis.parent_fact.source
```
