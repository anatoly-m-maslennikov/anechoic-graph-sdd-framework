---
Atom Family: SPEC
Atom ID: AN-S-5829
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
  - AN-S-5829@1
  - AN-S-5467@4
State:
  Status: archived
  Version: 2
---

## Summary

Atom Header Derived

## Meaning

Header Derived groups computed identity and carrier metadata.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5469
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header

def derived : PropertyManifest where
  property := ⟨"Derived"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Revision")
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Header
```
