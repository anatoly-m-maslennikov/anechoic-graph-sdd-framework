---
Atom Family: SPEC
Atom ID: AN-S-5494
Concern:
  Subject: Execution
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
  - AN-S-5494@1
  - AN-S-5494@2
  - AN-S-5494@3
State:
  Status: archived
  Version: 4
---

## Summary

Execution Property Manifest

## Meaning

In-Process Components share a process. A Process Component owns a process.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5504
import Anechoic.Atoms.AN_S_5824
namespace Component.Parameters

def execution : PropertyManifest where
  property := ⟨"Execution"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Layer")
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["In-Process", "Process"])
  }

end Component.Parameters
```
