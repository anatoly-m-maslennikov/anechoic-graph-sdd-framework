---
Atom Family: SPEC
Atom ID: AN-S-5512
Concern:
  Subject: Control Flow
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
  - AN-S-5512@1
  - AN-S-5512@2
State:
  Status: archived
  Version: 3
---

## Summary

Control Flow Axis Manifest

## Meaning

Control Flow distinguishes declarative and imperative Nodes.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5487
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5659
def control_flow_axis : AxisManifest where
  name := "Control Flow"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["Declarative", "Imperative"])
  applies_to := some ["Graph/Node"]

def control_flow_parent : ModelRelationFact :=
  axis_model_parent control_flow_axis axis.parent_fact.source
```
