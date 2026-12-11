---
Atom Family: SPEC
Atom ID: AN-S-5463
Concern:
  Subject: Relation
  Path: Atom.Header.Concern
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5463@1
  - AN-S-5463@2
  - AN-S-5463@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Header.Concern.Relation Manifest

## Meaning

The Relation describes how the Subject relates to the target.
The concern declaration supplies the Relation name.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5461
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Concern

def relation : PropertyManifest where
  property := ⟨"Relation"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  after := some (Atom.Header.concern.ref.child "Path")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern
```
