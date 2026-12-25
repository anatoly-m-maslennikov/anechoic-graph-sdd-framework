---
Atom Family: SPEC
Atom ID: AN-S-5448
Concern:
  Subject: Ticket
  Path: Atom.Header.Context
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5448@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.Context.Ticket Manifest

## Meaning

Ticket groups Context Properties for that role.

## Formal Manifest

```lean
namespace Atom.Header.Context

def ticket : PropertyManifest where
  property := ⟨"Ticket"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Specification")
  value := { cardinality := exactly 0 }

end Atom.Header.Context
```
