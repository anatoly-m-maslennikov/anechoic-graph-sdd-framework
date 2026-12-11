---
Atom Family: SPEC
Atom ID: AN-S-5692
Concern:
  Subject: Structure
  Path: Graph/Node//Artifact//SSOT//Realization
  Relation: IS_CONTAINED_BY
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5692@1
  - AN-S-5692@2
  - AN-S-5692@3
State:
  Status: archived
  Version: 4
---

## Summary

Structure Model Manifest

## Meaning

Realization Structure groups Packages.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5691
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def realization_structure : Node where
  ref := ⟨realization.ref.name ++ "/Structure"⟩
  properties := []
  authority := "SSOT"

def realization_structure_parent : ModelRelationFact :=
  ⟨realization_structure.ref.name, is_contained_by, realization.ref.name⟩
```
