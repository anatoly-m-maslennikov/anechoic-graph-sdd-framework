---
Atom Family: SPEC
Atom ID: AN-S-5747
Concern:
  Subject: Transitive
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
  - AN-S-5747@1
State:
  Status: archived
  Version: 2
---

## Summary

Transitive Axis Manifest

## Meaning

Transitive records whether a Relation is transitive.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
def transitive_axis : AxisManifest where
  name := "Transitive"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def transitive_parent : ModelRelationFact :=
  axis_model_parent transitive_axis axis.parent_fact.source
```
