---
Atom Family: SPEC
Atom ID: AN-S-5453
Concern:
  Subject: File
  Path: Atom.Derived.Carrier
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5453@1
State:
  Status: archived
  Version: 2
---

## Summary

File Property Manifest

## Meaning

File describes the expected file carrier.

## Formal Manifest

```lean
namespace Atom.Derived.Carrier

def file : PropertyManifest where
  property := ⟨"File"⟩
  subject := .owned (.property Atom.Derived.carrier.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Derived.Carrier
```
