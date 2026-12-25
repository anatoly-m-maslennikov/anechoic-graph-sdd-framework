---
Atom Family: SPEC
Atom ID: AN-S-5498
Concern:
  Subject: Layer
  Path: Component.Parameters
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5498@1
  - AN-S-5498@2
  - AN-S-5498@3
State:
  Status: archived
  Version: 4
---

## Summary

Component Layer Manifest

## Meaning

Layer is the integer position of an ordered Component among its siblings.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5504
import Anechoic.Atoms.AN_S_5824
namespace Component.Parameters

def layer : PropertyManifest where
  property := ⟨"Layer"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Ordering")
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Component.Parameters
```
