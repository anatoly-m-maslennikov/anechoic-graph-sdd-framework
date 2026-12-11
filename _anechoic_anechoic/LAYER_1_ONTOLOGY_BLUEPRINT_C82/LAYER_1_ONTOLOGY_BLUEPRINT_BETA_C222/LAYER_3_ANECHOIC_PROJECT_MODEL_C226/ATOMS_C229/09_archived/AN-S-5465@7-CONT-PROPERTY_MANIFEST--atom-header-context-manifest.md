---
Atom Family: SPEC
Atom ID: AN-S-5465
Concern:
  Subject: Context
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
  - AN-S-5465@6
  - AN-S-5465@5
  - AN-S-5465@4
  - AN-S-5465@1
  - AN-S-5465@2
  - AN-S-5465@3
State:
  Status: archived
  Version: 7
---

## Summary

Atom.Header.Context Manifest

## Meaning

Directive groups the metadata supplied for an Atom’s role.
The Template is one of its Properties.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5469
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header

def directive : PropertyManifest where
  property := ⟨"Directive"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Concern")
  value := { cardinality := exactly 0 }

end Atom.Header
```
