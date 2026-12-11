---
Atom Family: SPEC
Atom ID: AN-S-5661
Concern:
  Subject: Language
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5661@1
  - AN-S-5661@2
  - AN-S-5661@3
State:
  Status: archived
  Version: 4
---

## Summary

Language Property Manifest

## Meaning

Language identifies the source language of a Module.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5662
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.node module_node.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»
```
