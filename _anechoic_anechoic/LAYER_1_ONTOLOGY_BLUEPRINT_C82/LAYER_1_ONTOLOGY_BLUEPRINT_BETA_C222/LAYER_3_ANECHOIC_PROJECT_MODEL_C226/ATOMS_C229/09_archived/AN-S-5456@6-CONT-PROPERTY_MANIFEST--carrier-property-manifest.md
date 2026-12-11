---
Atom Family: SPEC
Atom ID: AN-S-5456
Concern:
  Subject: Carrier
  Path: Atom.Header
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5456@5
  - AN-S-5456@4
  - AN-S-5456@1
  - AN-S-5456@2
  - AN-S-5456@3
State:
  Status: archived
  Version: 6
---

## Summary

Carrier Property Manifest

## Meaning

Carrier groups the file carrier recorded for the Atom.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5469
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header

def carrier : PropertyManifest where
  property := ⟨"Carrier"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Revision")
  cardinality := ⟨0, some 1⟩
  value := { cardinality := exactly 0 }

end Atom.Header
```
