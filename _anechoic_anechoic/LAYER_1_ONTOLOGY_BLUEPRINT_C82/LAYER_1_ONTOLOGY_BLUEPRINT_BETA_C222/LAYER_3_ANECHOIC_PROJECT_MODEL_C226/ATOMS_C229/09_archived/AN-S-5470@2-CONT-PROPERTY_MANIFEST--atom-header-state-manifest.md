---
Atom Family: SPEC
Atom ID: AN-S-5470
Concern:
  Subject: State
  Path: Atom.Header
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5470@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.State Manifest

## Meaning

State groups the Atom's lifecycle Properties.
Its nested Properties carry the values.

## Formal Manifest

```lean
namespace Atom.Header

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Relations")
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom.Header
```
