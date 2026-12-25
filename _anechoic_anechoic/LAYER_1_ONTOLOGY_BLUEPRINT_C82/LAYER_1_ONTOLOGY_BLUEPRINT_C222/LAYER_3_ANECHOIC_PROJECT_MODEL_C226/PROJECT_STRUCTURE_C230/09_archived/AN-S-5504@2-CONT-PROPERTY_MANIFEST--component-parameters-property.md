---
Atom Family: SPEC
Atom ID: AN-S-5504
Concern:
  Subject: Parameters
  Path: Component
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5504@1
State:
  Status: archived
  Version: 2
---

## Summary

Component Parameters Property

## Meaning

Parameters groups the Component's ordering, execution, and implementation language.

## Formal Manifest

```lean
namespace Component

def parameters : PropertyManifest where
  property := ⟨"Parameters"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Parent"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Component
```
