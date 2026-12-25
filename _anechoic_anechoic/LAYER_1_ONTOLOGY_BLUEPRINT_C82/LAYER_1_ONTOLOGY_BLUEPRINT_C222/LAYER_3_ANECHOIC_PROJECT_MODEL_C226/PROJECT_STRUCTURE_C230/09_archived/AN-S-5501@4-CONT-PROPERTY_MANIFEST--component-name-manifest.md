---
Atom Family: SPEC
Atom ID: AN-S-5501
Concern:
  Subject: Name
  Path: Component
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5501@1
  - AN-S-5501@2
  - AN-S-5501@3
State:
  Status: archived
  Version: 4
---

## Summary

Component Name Manifest

## Meaning

A Component has one display name.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5500
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace Component

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun (text : String) => text.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component
```
