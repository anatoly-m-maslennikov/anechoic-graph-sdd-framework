---
Atom Family: SPEC
Atom ID: AN-S-5449
Concern:
  Subject: Priority
  Path: Atom.Header.Context.Ticket
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5449@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.Context.Ticket.Priority Manifest

## Meaning

A Ticket can declare one integer Priority.

## Formal Manifest

```lean
namespace Atom.Header.Context.Ticket

def priority : PropertyManifest where
  property := ⟨"Priority"⟩
  subject := .owned (.property Atom.Header.Context.ticket.ref)
  after := some (Atom.Header.Context.ticket.ref.child "Label")
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Ticket
```
