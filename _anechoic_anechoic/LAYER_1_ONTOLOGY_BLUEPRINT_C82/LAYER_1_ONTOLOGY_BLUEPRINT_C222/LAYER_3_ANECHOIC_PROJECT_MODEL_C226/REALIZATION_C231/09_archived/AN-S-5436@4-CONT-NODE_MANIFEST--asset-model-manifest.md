---
Atom Family: SPEC
Atom ID: AN-S-5436
Concern:
  Subject: Asset
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5436@1
  - AN-S-5436@2
  - AN-S-5436@3
State:
  Status: archived
  Version: 4
---

## Summary

Asset Model Manifest

## Meaning

Asset is the default Module type for a non-executable file.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5662
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def asset : Node where
  ref := ⟨module_node.ref.name ++ "//Asset"⟩
  properties := []
  authority := "SSOT"

def asset_parent : ModelRelationFact :=
  ⟨asset.ref.name, is_narrower_than, module_node.ref.name⟩
```
