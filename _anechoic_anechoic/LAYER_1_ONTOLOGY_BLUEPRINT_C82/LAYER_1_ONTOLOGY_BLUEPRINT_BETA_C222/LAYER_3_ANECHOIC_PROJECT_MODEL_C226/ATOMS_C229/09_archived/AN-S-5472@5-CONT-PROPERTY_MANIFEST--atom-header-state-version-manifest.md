---
Atom Family: SPEC
Atom ID: AN-S-5472
Concern:
  Subject: Version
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
  - AN-S-5472@4
  - AN-S-5472@1
  - AN-S-5472@2
  - AN-S-5472@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom.Header.State.Version Manifest

## Meaning

Version distinguishes revisions of the same Atom.
An exact revision reference pairs Version with Atom ID.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5470
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Revision

def version : PropertyManifest where
  property := ⟨"version"⟩
  subject := .owned (.property Atom.Header.revision.ref)
  after := some (Atom.Header.revision.ref.child "status")
  cardinality := exactly 1
  value := {
    format := Nat
    authority := some "SSOT"
    cardinality := exactly 1
    rule := some (.predicate (fun version => 1 ≤ version) (fun _ => inferInstance) (some 1))
  }

end Atom.Header.Revision
```
