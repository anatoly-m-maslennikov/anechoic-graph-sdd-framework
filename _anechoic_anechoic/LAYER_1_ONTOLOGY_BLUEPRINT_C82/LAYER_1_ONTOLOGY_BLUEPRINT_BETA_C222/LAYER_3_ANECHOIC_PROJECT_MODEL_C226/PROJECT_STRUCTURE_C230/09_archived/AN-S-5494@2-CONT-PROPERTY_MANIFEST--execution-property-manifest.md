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
State:
  Status: archived
  Version: 2
---

## Summary

Execution Property Manifest

## Meaning

In-Process Components share a process. A Process Component owns a process.

## Formal Manifest

```lean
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
