---
Atom Family: SPEC
Atom ID: AN-S-5665
Concern:
  Subject: Obligatoriness
  Path: Graph/Axis//Meta Axis
  Relation: IS_INSTANTIATION_OF
Context:
  Template: axis_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C225
  IS_REPLACEMENT_FOR:
  - AN-S-5665@1
State:
  Status: archived
  Version: 2
---

## Summary

Obligatoriness Axis Manifest

## Meaning

Obligatoriness classifies an Axis as Mandatory or Optional.
It is an instance of Meta Axis and is itself Mandatory.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5487
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5657
import Anechoic.Atoms.AN_S_5659
def axis_obligatoriness_values : List String := ["Mandatory", "Optional"]

def axis_obligatoriness : AxisManifest where
  name := "Obligatoriness"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list axis_obligatoriness_values)
  applies_to := some [axis.parent_fact.source]

def axis_obligatoriness_parent : ModelRelationFact :=
  axis_model_parent axis_obligatoriness meta_axis.parent_fact.source
```
