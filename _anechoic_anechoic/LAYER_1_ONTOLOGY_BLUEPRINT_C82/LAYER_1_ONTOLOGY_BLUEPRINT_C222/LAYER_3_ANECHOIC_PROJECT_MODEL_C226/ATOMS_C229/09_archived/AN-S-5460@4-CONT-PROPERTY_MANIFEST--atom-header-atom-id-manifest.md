---
Atom Family: SPEC
Atom ID: AN-S-5460
Concern:
  Subject: Atom ID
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
  - AN-S-5460@1
  - AN-S-5460@2
  - AN-S-5460@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Header.Atom ID Manifest

## Meaning

Atom ID identifies the Atom across Versions.
A reference to a specific revision pairs Atom ID with Version.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5469
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header

def id : PropertyManifest where
  property := ⟨"Atom ID"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Atom Family")
  cardinality := exactly 1
  value := { format := String, authority := some "SSOT", cardinality := exactly 1 }

end Atom.Header
```
