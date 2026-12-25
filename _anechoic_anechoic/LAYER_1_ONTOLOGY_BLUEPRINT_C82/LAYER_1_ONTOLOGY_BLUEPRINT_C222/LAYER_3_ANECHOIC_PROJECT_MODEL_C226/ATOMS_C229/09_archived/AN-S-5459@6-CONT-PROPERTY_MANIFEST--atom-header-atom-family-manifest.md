---
Atom Family: SPEC
Atom ID: AN-S-5459
Concern:
  Subject: Role
  Path: Atom.Header.Identity
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5459@5
  - AN-S-5459@4
  - AN-S-5459@1
  - AN-S-5459@2
  - AN-S-5459@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.Atom Family Manifest

## Meaning

Role distinguishes Specification, Project Config, Task, Issue, and Asset. The middle segment of the Atom ID uses the first letter of each word in the Role name.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5824
import Anechoic.Atoms.AN_S_5830
namespace Atom.Header.Identity

def role : PropertyManifest where
  property := ⟨"Role"⟩
  subject := .owned (.property Atom.Header.identity.ref)
  after := some (Atom.Header.identity.ref.child "Node kind")
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list ["Specification", "Project Config", "Task", "Issue", "Asset"])
    authority := some "SSOT"
  }

end Atom.Header.Identity
```
