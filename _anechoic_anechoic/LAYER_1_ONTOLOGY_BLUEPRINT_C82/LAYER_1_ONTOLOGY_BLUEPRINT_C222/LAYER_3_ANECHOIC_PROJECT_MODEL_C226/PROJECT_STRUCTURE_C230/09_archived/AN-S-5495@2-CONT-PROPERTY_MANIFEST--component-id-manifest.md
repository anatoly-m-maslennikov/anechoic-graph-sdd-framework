---
Atom Family: SPEC
Atom ID: AN-S-5495
Concern:
  Subject: ID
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
  - AN-S-5495@1
State:
  Status: archived
  Version: 2
---

## Summary

Component ID Manifest

## Meaning

The ID identifies the Component across name and folder changes.

## Formal Manifest

```lean
namespace Component

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node component.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun (text : String) => text.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component
```
