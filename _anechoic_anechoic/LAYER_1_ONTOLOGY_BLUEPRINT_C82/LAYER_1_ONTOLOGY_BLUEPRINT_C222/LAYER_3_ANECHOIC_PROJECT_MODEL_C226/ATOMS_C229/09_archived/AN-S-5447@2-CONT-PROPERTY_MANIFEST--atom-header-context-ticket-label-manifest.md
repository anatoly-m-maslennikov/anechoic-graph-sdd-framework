---
Atom Family: SPEC
Atom ID: AN-S-5447
Concern:
  Subject: Label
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
  - AN-S-5447@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.Context.Ticket.Label Manifest

## Meaning

Label gives a Ticket a navigation value.

## Formal Manifest

```lean
namespace Atom.Header.Context.Ticket

def label : PropertyManifest where
  property := ⟨"Label"⟩
  subject := .owned (.property Atom.Header.Context.ticket.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context.Ticket
```
