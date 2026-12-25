---
Atom Family: SPEC
Atom ID: AN-S-5648
Concern:
  Subject: Graph Scope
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
  - AN-S-5648@1
  - AN-S-5648@2
  - AN-S-5648@3
State:
  Status: archived
  Version: 4
---

## Summary

Graph Scope Axis Manifest

## Meaning

Graph Scope distinguishes Model declarations from Structure instances.
A Relation endpoint may admit either scope or both.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5530
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5825
def graph_scope : AxisManifest where
  name := "Graph Scope"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list ["Model", "Structure"])

def graph_scope_parent : ModelRelationFact :=
  axis_model_parent graph_scope axis.parent_fact.source
```
