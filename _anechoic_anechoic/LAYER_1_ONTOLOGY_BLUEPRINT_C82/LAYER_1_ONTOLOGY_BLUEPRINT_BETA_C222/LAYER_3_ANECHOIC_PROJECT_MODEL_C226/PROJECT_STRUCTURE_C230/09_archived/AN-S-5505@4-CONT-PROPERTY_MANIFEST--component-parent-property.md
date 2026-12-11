---
Atom Family: SPEC
Atom ID: AN-S-5505
Concern:
  Subject: Parent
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
  - AN-S-5505@1
  - AN-S-5505@2
  - AN-S-5505@3
State:
  Status: archived
  Version: 4
---

## Summary

Component Parent Property

## Meaning

Parent identifies the direct owning Component.
A top-level Component can omit Parent.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5500
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace Component

def parent : PropertyManifest where
  property := ⟨"Parent"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Name"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => value.trimAscii.isEmpty = false) (fun _ => inferInstance))
  }

end Component
```
