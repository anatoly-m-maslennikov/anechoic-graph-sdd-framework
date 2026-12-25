---
Atom Family: SPEC
Atom ID: AN-S-5456
Concern:
  Subject: Carrier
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
  - AN-S-5456@4
  - AN-S-5456@1
  - AN-S-5456@2
  - AN-S-5456@3
State:
  Status: archived
  Version: 5
---

## Summary

Carrier Property Manifest

## Meaning

Carrier groups the expected materialization of the Atom.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5824
import Anechoic.Atoms.AN_S_5829
namespace Atom.Header.Derived

def carrier : PropertyManifest where
  property := ⟨"Carrier"⟩
  subject := .owned (.property Atom.Header.derived.ref)
  after := some (Atom.Header.derived.ref.child "Ref ID")
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Header.Derived
```
