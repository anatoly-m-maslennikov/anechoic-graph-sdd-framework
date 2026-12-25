---
Atom Family: SPEC
Atom ID: AN-S-5751
Concern:
  Subject: Unit
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_CONTAINED_BY
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5751@1
  - AN-S-5751@2
  - AN-S-5751@3
State:
  Status: archived
  Version: 4
---

## Summary

Unit Model Manifest

## Meaning

A Unit is a class, function, or method in a Module.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5662
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def unit : Node where
  ref := ⟨module_node.ref.name ++ "/Unit"⟩
  properties := ["Form"]
  authority := "SSOT"

def unit_parent : ModelRelationFact :=
  ⟨unit.ref.name, is_contained_by, module_node.ref.name⟩
```
