---
Atom Family: SPEC
Atom ID: AN-S-5502
Concern:
  Subject: Ordering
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
  - AN-S-5502@1
  - AN-S-5502@2
  - AN-S-5502@3
State:
  Status: archived
  Version: 4
---

## Summary

Component Ordering Manifest

## Meaning

Ordering declares whether the Component participates in sibling layer order.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5504
import Anechoic.Atoms.AN_S_5824
namespace Component.Parameters

def ordering : PropertyManifest where
  property := ⟨"Ordering"⟩
  subject := .owned (.property Component.parameters.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Ordered", "Unordered"])
  }

end Component.Parameters
```
