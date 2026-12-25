---
Atom Family: SPEC
Atom ID: AN-S-5726
Concern:
  Subject: Tests Module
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
  - AN-S-5726@1
  - AN-S-5726@2
  - AN-S-5726@3
State:
  Status: archived
  Version: 4
---

## Summary

Tests Module Model Manifest

## Meaning

A Tests Module carries executable code inside a Tests Package.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5662
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def tests_module : Node where
  ref := ⟨module_node.ref.name ++ "//Tests Module"⟩
  properties := []
  authority := "SSOT"

def tests_module_parent : ModelRelationFact :=
  ⟨tests_module.ref.name, is_narrower_than, module_node.ref.name⟩
```
