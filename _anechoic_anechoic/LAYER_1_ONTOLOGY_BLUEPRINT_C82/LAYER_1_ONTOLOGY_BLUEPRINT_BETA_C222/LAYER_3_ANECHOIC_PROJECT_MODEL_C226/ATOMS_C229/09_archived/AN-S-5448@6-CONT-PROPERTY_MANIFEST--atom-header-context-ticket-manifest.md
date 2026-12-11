---
Atom Family: SPEC
Atom ID: AN-S-5448
Concern:
  Subject: Ticket
  Path: Atom.Header.Directive
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5448@5
  - AN-S-5448@4
  - AN-S-5448@1
  - AN-S-5448@2
  - AN-S-5448@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.Context.Ticket Manifest

## Meaning

Ticket groups Context Properties for that role.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5465
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Directive

def ticket : PropertyManifest where
  property := ⟨"Ticket"⟩
  subject := .owned (.property Atom.Header.directive.ref)
  after := some (Atom.Header.directive.ref.child "Specification")
  value := { cardinality := exactly 0 }

end Atom.Header.Directive
```
