---
Atom Family: SPEC
Atom ID: AN-S-5456
Concern:
  Subject: Carrier
  Path: Atom.Derived
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5456@1
State:
  Status: archived
  Version: 2
---

## Summary

Carrier Property Manifest

## Meaning

Carrier groups the expected materialization of the Atom.

## Formal Manifest

```lean
namespace Atom.Derived

def carrier : PropertyManifest where
  property := ⟨"Carrier"⟩
  subject := .owned (.property Atom.derived.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Derived
```
