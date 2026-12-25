---
Atom Family: SPEC
Atom ID: AN-S-5437
Concern:
  Subject: Asset Package
  Path: Graph/Node//Artifact//SSOT//Realization/Structure/Package
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5437@1
  - AN-S-5437@2
  - AN-S-5437@3
State:
  Status: archived
  Version: 4
---

## Summary

Asset Package Model Manifest

## Meaning

An Asset Package groups non-executable assets.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5667
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def asset_package : Node where
  ref := ⟨package.ref.name ++ "//Asset Package"⟩
  properties := []
  authority := "SSOT"

def asset_package_parent : ModelRelationFact :=
  ⟨asset_package.ref.name, is_narrower_than, package.ref.name⟩
```
