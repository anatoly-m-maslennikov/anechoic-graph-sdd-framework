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
  - AN-S-5507@3
State:
  Status: archived
  Version: 4
---

## Summary

Component Relations Property

## Meaning

Relations groups links to formal Spec sections and owned API Endpoints.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5500
import Anechoic.Atoms.AN_S_5769
import Anechoic.Atoms.AN_S_5770
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
import Anechoic.Atoms.AN_S_5824
namespace Component

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Parameters"]⟩
  child_names := some (.closed_list [has_formal_spec.name, has_endpoints.name])
  value := { cardinality := exactly 0 }

end Component
```
