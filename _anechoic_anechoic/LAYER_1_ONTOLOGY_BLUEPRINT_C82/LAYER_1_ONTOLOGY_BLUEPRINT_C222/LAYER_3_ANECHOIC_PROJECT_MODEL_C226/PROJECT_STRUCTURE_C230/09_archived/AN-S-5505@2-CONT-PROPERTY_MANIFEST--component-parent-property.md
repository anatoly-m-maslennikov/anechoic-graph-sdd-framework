---
Atom Family: SPEC
Atom ID: AN-S-5505
Concern:
  Subject: Parent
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
  - AN-S-5505@1
State:
  Status: archived
  Version: 2
---

## Summary

Component Parent Property

## Meaning

Parent identifies the direct owning Component.
A top-level Component can omit Parent.

## Formal Manifest

```lean
namespace Component

def parent : PropertyManifest where
  property := ⟨"Parent"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Name"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => value.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component
```
