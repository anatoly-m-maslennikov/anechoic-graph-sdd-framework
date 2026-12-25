---
Atom Family: SPEC
Atom ID: AN-S-5451
Concern:
  Subject: Endpoint
  Path: Atom.Header.Context.Ticket.Target
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5451@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.Context.Ticket.Target.Endpoint Manifest

## Meaning

Endpoint is the ID of the Target API Endpoint.

## Formal Manifest

```lean
namespace Atom.Header.Context.Ticket.Target

def endpoint : PropertyManifest where
  property := ⟨"Endpoint"⟩
  subject := .owned (.property Atom.Header.Context.Ticket.target.ref)
  after := some (Atom.Header.Context.Ticket.target.ref.child "Component")
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value =>
      (value.startsWith "EP" && value.length > 2 &&
        (value.drop 2).toString.toList.all Char.isDigit) = true) (fun _ => inferInstance))
  }

end Atom.Header.Context.Ticket.Target
```
