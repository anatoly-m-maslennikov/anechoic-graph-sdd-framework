---
Atom Family: SPEC
Atom ID: AN-S-5467
Concern:
  Subject: Derived
  Path: Atom.Header
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5467@1
  - AN-S-5467@2
  - AN-S-5467@3
State:
  Status: archived
  Version: 4
---

## Summary

Derived Property Manifest

## Meaning

Header Derived groups computed identity values.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5469
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header

def derived : PropertyManifest where
  property := ⟨"Derived"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Concern")
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Header
```
