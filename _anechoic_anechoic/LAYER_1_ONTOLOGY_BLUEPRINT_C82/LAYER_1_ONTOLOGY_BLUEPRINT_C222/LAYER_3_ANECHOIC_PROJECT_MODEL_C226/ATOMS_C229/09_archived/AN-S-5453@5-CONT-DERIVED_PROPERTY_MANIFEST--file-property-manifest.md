---
Atom Family: SPEC
Atom ID: AN-S-5453
Concern:
  Subject: File
  Path: Atom.Header.Derived.Carrier
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5453@4
  - AN-S-5453@1
  - AN-S-5453@2
  - AN-S-5453@3
State:
  Status: archived
  Version: 5
---

## Summary

File Property Manifest

## Meaning

File describes the expected file carrier.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5456
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Derived.Carrier

def file : PropertyManifest where
  property := ⟨"File"⟩
  subject := .owned (.property Atom.Header.Derived.carrier.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom.Header.Derived.Carrier
```
