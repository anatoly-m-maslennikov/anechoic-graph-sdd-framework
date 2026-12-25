---
Atom Family: SPEC
Atom ID: AN-S-5455
Concern:
  Subject: Path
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
  - AN-S-5455@1
State:
  Status: archived
  Version: 2
---

## Summary

Path Property Manifest

## Meaning

Path describes the expected file location from the Atom and its declared placement.

## Formal Manifest

```lean
namespace Atom.Derived.Carrier.File

def path : PropertyManifest where
  property := ⟨"Path"⟩
  subject := .owned (.property Atom.Derived.Carrier.file.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Derived.Carrier.File
```
