---
Atom Family: SPEC
Atom ID: AN-S-5529
Concern:
  Subject: Functional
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
  - AN-S-5529@1
  - AN-S-5529@2
  - AN-S-5529@3
State:
  Status: archived
  Version: 4
---

## Summary

Functional Axis Manifest

## Meaning

Functional records whether a Relation is functional.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5825
def functional_axis : AxisManifest where
  name := "Functional"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def functional_parent : ModelRelationFact :=
  axis_model_parent functional_axis axis.parent_fact.source
```
