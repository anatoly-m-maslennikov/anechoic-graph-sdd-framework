---
Atom Family: SPEC
Atom ID: AN-S-5757
Concern:
  Subject: ANSWERS
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5757@1
  - AN-S-5757@2
  - AN-S-5757@3
State:
  Status: archived
  Version: 4
---

## Summary

ANSWERS

## Meaning

Relate a Component Solution to its Component Manifest.
The Solution explains how the Component meets the Manifest's Contract.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5794
import Anechoic.Atoms.AN_S_5823
def answers : Relation where
  name := "ANSWERS"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Solution"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure Manifest//Component Manifest"] } }
  ]
  definition := .ssot

def answers_parent : ModelRelationFact :=
  relation_model_parent answers
```
