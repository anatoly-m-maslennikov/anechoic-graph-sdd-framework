---
Atom Family: SPEC
Atom ID: AN-S-5465
Concern:
  Subject: Context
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
  - AN-S-5465@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.Context Manifest

## Meaning

Context groups the Atom’s authoring metadata.
The Template is one of its Properties.

## Formal Manifest

```lean
namespace Atom.Header

def context : PropertyManifest where
  property := ⟨"Context"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Derived")
  value := { cardinality := exactly 0 }

end Atom.Header
```
