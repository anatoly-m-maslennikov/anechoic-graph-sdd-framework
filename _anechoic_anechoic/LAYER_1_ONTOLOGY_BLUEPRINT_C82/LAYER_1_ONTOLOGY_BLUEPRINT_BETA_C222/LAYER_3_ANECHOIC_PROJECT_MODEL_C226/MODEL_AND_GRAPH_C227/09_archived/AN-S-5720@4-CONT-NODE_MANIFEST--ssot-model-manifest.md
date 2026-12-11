---
Atom Family: SPEC
Atom ID: AN-S-5720
Concern:
  Subject: SSOT
  Path: Graph/Node//Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C227
  IS_REPLACEMENT_FOR:
  - AN-S-5720@1
  - AN-S-5720@2
  - AN-S-5720@3
State:
  Status: archived
  Version: 4
---

## Summary

SSOT Model Manifest

## Meaning

An SSOT Artifact provides the source of truth for what it represents.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5433
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def ssot_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//SSOT"⟩
  properties := []
  authority := "SSOT"

def ssot_artifact_parent : ModelRelationFact :=
  ⟨ssot_artifact.ref.name, is_narrower_than, artifact.ref.name⟩
```
