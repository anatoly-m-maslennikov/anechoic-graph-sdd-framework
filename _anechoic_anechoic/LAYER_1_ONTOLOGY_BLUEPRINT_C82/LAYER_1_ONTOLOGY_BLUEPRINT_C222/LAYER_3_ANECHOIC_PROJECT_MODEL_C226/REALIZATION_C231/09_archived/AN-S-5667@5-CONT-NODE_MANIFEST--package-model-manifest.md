---
Atom Family: SPEC
Atom ID: AN-S-5667
Concern:
  Subject: Package
  Path: Graph/Node//Artifact//SSOT//Realization/Structure
  Relation: IS_CONTAINED_BY
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5667@4
  - AN-S-5667@1
  - AN-S-5667@2
  - AN-S-5667@3
State:
  Status: archived
  Version: 5
---

## Summary

Package Model Manifest

## Meaning

A Package groups implementation or asset files in a folder.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5834
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5692
import Anechoic.Atoms.AN_S_5789
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def package : Node where
  ref := ⟨package_model_address⟩
  properties := []
  authority := "SSOT"

def package_parent : ModelRelationFact :=
  ⟨package.ref.name, is_contained_by, realization_structure.ref.name⟩
```
