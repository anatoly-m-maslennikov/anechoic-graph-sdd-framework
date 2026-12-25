---
Atom Family: SPEC
Atom ID: AN-S-5496
Concern:
  Subject: Language
  Path: Component.Parameters
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

Component Language Manifest

## Meaning

Language lists the implementation languages of a Component.
It accepts any language name. Components with no implementation can omit it.

## Formal Manifest

```lean
namespace Component.Parameters

def language : PropertyManifest where
  property := ⟨"Language"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Runtime Role")
  value := { format := String, cardinality := ⟨1, none⟩, authority := some "SSOT" }

end Component.Parameters
```
