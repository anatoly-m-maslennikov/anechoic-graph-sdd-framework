---
Atom Family: SPEC
Atom ID: AN-S-5449
Concern:
  Subject: Priority
  Path: Atom.Header.Directive.Ticket
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5449@5
  - AN-S-5449@4
  - AN-S-5449@1
  - AN-S-5449@2
  - AN-S-5449@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.Context.Ticket.Priority Manifest

## Meaning

A Ticket can declare one integer Priority.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5448
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Directive.Ticket

def priority : PropertyManifest where
  property := ⟨"Priority"⟩
  subject := .owned (.property Atom.Header.Directive.ticket.ref)
  after := some (Atom.Header.Directive.ticket.ref.child "Label")
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Directive.Ticket
```
