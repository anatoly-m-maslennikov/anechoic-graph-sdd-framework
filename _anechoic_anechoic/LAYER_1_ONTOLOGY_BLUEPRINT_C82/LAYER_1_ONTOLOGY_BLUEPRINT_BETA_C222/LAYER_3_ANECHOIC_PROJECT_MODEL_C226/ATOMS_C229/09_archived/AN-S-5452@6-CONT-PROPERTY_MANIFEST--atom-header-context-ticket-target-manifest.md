---
Atom Family: SPEC
Atom ID: AN-S-5452
Concern:
  Subject: Target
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
  - AN-S-5452@5
  - AN-S-5452@4
  - AN-S-5452@1
  - AN-S-5452@2
  - AN-S-5452@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.Context.Ticket.Target Manifest

## Meaning

A Ticket Target names a Component, an API Endpoint, or both.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5448
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Directive.Ticket

def target : PropertyManifest where
  property := ⟨"Target"⟩
  subject := .owned (.property Atom.Header.Directive.ticket.ref)
  after := some (Atom.Header.Directive.ticket.ref.child "Priority")
  value := { cardinality := exactly 0 }

end Atom.Header.Directive.Ticket
```
