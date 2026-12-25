---
Atom Family: SPEC
Atom ID: AN-S-5447
Concern:
  Subject: Label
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
  - AN-S-5447@5
  - AN-S-5447@4
  - AN-S-5447@1
  - AN-S-5447@2
  - AN-S-5447@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.Context.Ticket.Label Manifest

## Meaning

Label gives a Ticket a navigation value.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5448
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Directive.Ticket

def label : PropertyManifest where
  property := ⟨"Label"⟩
  subject := .owned (.property Atom.Header.Directive.ticket.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Directive.Ticket
```
