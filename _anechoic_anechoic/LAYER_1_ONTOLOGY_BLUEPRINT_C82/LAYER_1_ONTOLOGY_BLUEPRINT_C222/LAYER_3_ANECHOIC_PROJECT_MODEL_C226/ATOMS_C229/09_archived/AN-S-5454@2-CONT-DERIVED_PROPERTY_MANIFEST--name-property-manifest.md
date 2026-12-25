---
Atom Family: SPEC
Atom ID: AN-S-5454
Concern:
  Subject: Name
  Path: Atom.Derived.Carrier.File
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5454@1
State:
  Status: archived
  Version: 2
---

## Summary

Name Property Manifest

## Meaning

Name describes the expected filename from revision identity, template or navigation tokens, and Summary.

## Formal Manifest

```lean
namespace Atom.Derived.Carrier.File

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.property Atom.Derived.Carrier.file.ref)
  after := some (Atom.Derived.Carrier.file.ref.child "Path")
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Derived.Carrier.File
```
