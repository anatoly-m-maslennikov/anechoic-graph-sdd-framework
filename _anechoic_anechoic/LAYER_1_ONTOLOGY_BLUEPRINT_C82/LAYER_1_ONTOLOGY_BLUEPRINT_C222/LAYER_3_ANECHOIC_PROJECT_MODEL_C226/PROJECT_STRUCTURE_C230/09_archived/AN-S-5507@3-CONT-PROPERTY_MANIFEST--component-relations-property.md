---
Atom Family: SPEC
Atom ID: AN-S-5507
Concern:
  Subject: Relations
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
  - AN-S-5507@1
  - AN-S-5507@2
State:
  Status: archived
  Version: 3
---

## Summary

Component Relations Property

## Meaning

Relations groups links to formal Spec sections and owned API Endpoints.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5500
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
namespace Component

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Parameters"]⟩
  value := { cardinality := exactly 0 }

end Component
```
