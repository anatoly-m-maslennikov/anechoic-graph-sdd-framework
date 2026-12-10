---
Atom Family: SPEC
Atom ID: AN-S-5725
Concern:
  Subject: Temporality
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
  - AN-S-5725@1
State:
  Status: archived
  Version: 2
---

## Summary

Temporality Axis Manifest

## Meaning

Temporality distinguishes continuants and occurrents.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def temporality_axis : AxisManifest where
  name := "Temporality"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["Continuant", "Occurrent"])
  applies_to := some ["Graph/Node", "Actor"]

def temporality_parent : ModelRelationFact :=
  axis_model_parent temporality_axis axis.parent_fact.source
```
