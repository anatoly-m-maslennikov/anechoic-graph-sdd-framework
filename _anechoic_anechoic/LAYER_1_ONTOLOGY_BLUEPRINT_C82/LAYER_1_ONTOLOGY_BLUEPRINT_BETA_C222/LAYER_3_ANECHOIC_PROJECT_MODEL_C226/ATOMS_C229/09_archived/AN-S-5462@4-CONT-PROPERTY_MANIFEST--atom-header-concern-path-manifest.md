---
Atom Family: SPEC
Atom ID: AN-S-5462
Concern:
  Subject: Path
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
  - AN-S-5462@1
  - AN-S-5462@2
  - AN-S-5462@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Header.Concern.Path Manifest

## Meaning

The Path locates the concern target.
It gives the Subject its context.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5461
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Concern

def path : PropertyManifest where
  property := ⟨"Path"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  after := some (Atom.Header.concern.ref.child "Subject")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern
```
