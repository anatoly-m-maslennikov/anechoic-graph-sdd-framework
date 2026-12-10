---
Atom Family: SPEC
Atom ID: AN-S-5469
Concern:
  Subject: Header
  Path: Atom
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5469@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header Manifest

## Meaning

Header holds an Atom's identifying and descriptive Properties.
Its nested Properties carry the values.

## Formal Manifest

```lean
namespace Atom

def header : PropertyManifest where
  property := ⟨"Header"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom
```
