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
State:
  Status: archived
  Version: 2
---

## Summary

Language Property Manifest

## Meaning

Language identifies the source language of a Module.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.node module_node.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module»
```
