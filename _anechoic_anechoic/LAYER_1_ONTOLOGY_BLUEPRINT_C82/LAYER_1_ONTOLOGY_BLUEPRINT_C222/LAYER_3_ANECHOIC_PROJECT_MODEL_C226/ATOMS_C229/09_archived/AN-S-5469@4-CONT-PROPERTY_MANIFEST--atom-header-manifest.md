---
Atom Family: SPEC
Atom ID: AN-S-5469
Concern:
  Subject: Header
  Path: Atom
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5469@1
  - AN-S-5469@2
  - AN-S-5469@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Header Manifest

## Meaning

Header holds an Atom's identifying and descriptive Properties.
Its nested Properties carry the values.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5473
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace Atom

def header : PropertyManifest where
  property := ⟨"Header"⟩
  subject := .owned (.node atom.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom
```
