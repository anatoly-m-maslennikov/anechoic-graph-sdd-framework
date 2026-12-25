---
Atom Family: SPEC
Atom ID: AN-S-5454
Concern:
  Subject: Name
  Path: Atom.Header.Derived.Carrier.File
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5454@4
  - AN-S-5454@1
  - AN-S-5454@2
  - AN-S-5454@3
State:
  Status: archived
  Version: 5
---

## Summary

Name Property Manifest

## Meaning

Name describes the expected filename from revision identity, template or navigation tokens, and Summary.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5453
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Derived.Carrier.File

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.property Atom.Header.Derived.Carrier.file.ref)
  after := some (Atom.Header.Derived.Carrier.file.ref.child "Path")
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "Derived" }

end Atom.Header.Derived.Carrier.File
```
