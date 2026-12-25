---
Atom Family: SPEC
Atom ID: AN-S-5429
Concern:
  Subject: Agentic Package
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
  - AN-S-5429@1
  - AN-S-5429@2
  - AN-S-5429@3
State:
  Status: archived
  Version: 4
---

## Summary

Agentic Package Model Manifest

## Meaning

The `__agentic` folder suffix marks an Agentic Package and its descendants.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5667
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def agentic_package : Node where
  ref := ⟨package.ref.name ++ "//Agentic Package"⟩
  properties := []
  authority := "SSOT"

def agentic_package_parent : ModelRelationFact :=
  ⟨agentic_package.ref.name, is_narrower_than, package.ref.name⟩
```
