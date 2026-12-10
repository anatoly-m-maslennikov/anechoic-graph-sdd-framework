---
Atom Family: SPEC
Atom ID: AN-S-5509
Concern:
  Subject: Runtime Role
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
  - AN-S-5509@1
State:
  Status: archived
  Version: 2
---

## Summary

Component Runtime Role Property

## Meaning

The Root Runtime starts and manages the system's runtimes.

## Formal Manifest

```lean
namespace Component.Parameters

def runtime_role : PropertyManifest where
  property := ⟨"Runtime Role"⟩
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Execution")
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["Root Runtime"])
  }

end Component.Parameters
```
