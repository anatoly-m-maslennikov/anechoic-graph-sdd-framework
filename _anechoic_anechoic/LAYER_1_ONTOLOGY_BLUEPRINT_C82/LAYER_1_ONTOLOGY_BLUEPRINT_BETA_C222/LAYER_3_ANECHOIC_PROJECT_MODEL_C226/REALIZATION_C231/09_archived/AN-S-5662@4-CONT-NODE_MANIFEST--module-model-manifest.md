---
Atom Family: SPEC
Atom ID: AN-S-5662
Concern:
  Subject: Module
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts
  Relation: IS_CONTAINED_BY
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5662@1
  - AN-S-5662@2
  - AN-S-5662@3
State:
  Status: archived
  Version: 4
---

## Summary

Module Model Manifest

## Meaning

A Module is one implementation source file.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5511
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def module_node : Node where
  ref := ⟨content_artifacts.ref.name ++ "/Module"⟩
  properties := ["Language"]
  authority := "SSOT"

def module_parent : ModelRelationFact :=
  ⟨module_node.ref.name, is_contained_by, content_artifacts.ref.name⟩
```
