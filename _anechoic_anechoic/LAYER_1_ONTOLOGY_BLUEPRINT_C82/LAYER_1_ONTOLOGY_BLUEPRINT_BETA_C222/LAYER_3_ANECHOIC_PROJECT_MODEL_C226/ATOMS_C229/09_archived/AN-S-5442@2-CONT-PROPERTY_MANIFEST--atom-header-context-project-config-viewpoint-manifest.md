---
Atom Family: SPEC
Atom ID: AN-S-5442
Concern:
  Subject: Viewpoint
  Path: Atom.Header.Context.Project Config
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5442@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.Context.Project Config.Viewpoint Manifest

## Meaning

Viewpoint identifies the Project Config's perspective.

## Formal Manifest

```lean
namespace Atom.Header.Context.«Project Config»

def viewpoint : PropertyManifest where
  property := ⟨"Viewpoint"⟩
  subject := .owned (.property Atom.Header.Context.project_config.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.«Project Config»
```
