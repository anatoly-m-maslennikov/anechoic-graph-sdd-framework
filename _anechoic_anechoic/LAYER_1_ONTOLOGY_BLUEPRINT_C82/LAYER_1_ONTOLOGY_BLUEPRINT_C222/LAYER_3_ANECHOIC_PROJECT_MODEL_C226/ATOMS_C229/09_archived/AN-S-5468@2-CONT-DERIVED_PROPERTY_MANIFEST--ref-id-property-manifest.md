---
Atom Family: SPEC
Atom ID: AN-S-5468
Concern:
  Subject: Ref ID
  Path: Atom.Header.Derived
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5468@1
State:
  Status: archived
  Version: 2
---

## Summary

Ref ID Property Manifest

## Meaning

Ref ID identifies an exact Atom revision. It derives from Atom ID, Version, and Status.

## Formal Manifest

```lean
namespace Atom.Header.Derived

def ref_id : PropertyManifest where
  property := ⟨"Ref ID"⟩
  subject := .owned (.property Atom.Header.derived.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Header.Derived
```
