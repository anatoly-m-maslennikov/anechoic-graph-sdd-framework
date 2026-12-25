---
Atom Family: SPEC
Atom ID: AN-S-5676
Concern:
  Subject: Programmatic Package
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
  - AN-S-5676@1
  - AN-S-5676@2
  - AN-S-5676@3
State:
  Status: archived
  Version: 4
---

## Summary

Programmatic Package Model Manifest

## Meaning

An unmarked Package with at least one executable file is a Programmatic Package.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5667
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def programmatic_package : Node where
  ref := ⟨package.ref.name ++ "//Programmatic Package"⟩
  properties := []
  authority := "SSOT"

def programmatic_package_parent : ModelRelationFact :=
  ⟨programmatic_package.ref.name, is_narrower_than, package.ref.name⟩
```
