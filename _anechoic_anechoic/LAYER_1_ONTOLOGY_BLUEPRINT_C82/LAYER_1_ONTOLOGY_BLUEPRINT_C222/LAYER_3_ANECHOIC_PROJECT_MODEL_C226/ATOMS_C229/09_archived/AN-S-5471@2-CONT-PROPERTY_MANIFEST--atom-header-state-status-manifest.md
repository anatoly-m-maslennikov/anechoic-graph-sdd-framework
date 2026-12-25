---
Atom Family: SPEC
Atom ID: AN-S-5471
Concern:
  Subject: Status
  Path: Atom.Header.State
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5471@1
State:
  Status: archived
  Version: 2
---

## Summary

Atom.Header.State.Status Manifest

## Meaning

Status records the Atom's lifecycle state.
`Status :: active` declares an allowed String value for this open list.
The Status Manifests assign values and groups by Atom family.

## Formal Manifest

```lean
namespace Atom.Header.State

def status : PropertyManifest where
  property := ⟨"Status"⟩
  subject := .owned (.property Atom.Header.state.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, rule := some .open_list }

end Atom.Header.State
```
