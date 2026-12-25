---
Atom Family: SPEC
Atom ID: AN-S-5457
Concern:
  Subject: Derived
  Path: Atom
  Relation: IS_PROPERTY_OF
Context:
  Template: derived_property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5457@1
  - AN-S-5457@2
  - AN-S-5457@3
State:
  Status: archived
  Version: 4
---

## Summary

Derived Property Manifest

## Meaning

Derived groups read-only Atom values computed from their source data.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5473
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace Atom

def derived : PropertyManifest where
  property := ⟨"Derived"⟩
  subject := .owned (.node atom.ref)
  after := some ⟨some atom.ref, ["Content"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0, authority := some "Derived" }

end Atom
```
