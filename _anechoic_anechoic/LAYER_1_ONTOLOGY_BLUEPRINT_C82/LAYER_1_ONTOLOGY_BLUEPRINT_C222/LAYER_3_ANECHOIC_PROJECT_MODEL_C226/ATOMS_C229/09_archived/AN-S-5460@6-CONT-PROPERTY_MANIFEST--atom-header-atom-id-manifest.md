---
Atom Family: SPEC
Atom ID: AN-S-5460
Concern:
  Subject: Atom ID
  Path: Atom.Header
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5460@5
  - AN-S-5460@4
  - AN-S-5460@1
  - AN-S-5460@2
  - AN-S-5460@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.Atom ID Manifest

## Meaning

ID identifies the Atom across Versions. Its segments contain two uppercase letters, one or two uppercase letters, and at least three decimal digits, separated by hyphens.
A reference to a specific revision pairs Atom ID with Version.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5824
import Anechoic.Atoms.AN_S_5830
namespace Atom.Header.Identity

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.property Atom.Header.identity.ref)
  after := some (Atom.Header.identity.ref.child "Role")
  cardinality := exactly 1
  value := {
    format := String
    authority := some "SSOT"
    cardinality := exactly 1
    rule := some (.predicate (fun value =>
      (let uppercase := fun (char : Char) => 'A' ≤ char && char ≤ 'Z'
        match value.splitOn "-" with
        | [project_code, code, number] =>
          project_code.length == 2 && project_code.toList.all uppercase &&
            (code.length == 1 || code.length == 2) && code.toList.all uppercase &&
            number.length ≥ 3 && number.toList.all Char.isDigit
        | _ => false) = true) (fun _ => inferInstance) (some "AN-S-100"))
  }

end Atom.Header.Identity
```
