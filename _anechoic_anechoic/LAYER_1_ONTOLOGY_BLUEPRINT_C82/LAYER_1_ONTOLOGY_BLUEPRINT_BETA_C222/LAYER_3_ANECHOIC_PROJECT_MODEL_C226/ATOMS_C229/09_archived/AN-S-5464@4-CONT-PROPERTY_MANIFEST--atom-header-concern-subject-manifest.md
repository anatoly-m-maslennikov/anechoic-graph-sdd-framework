---
Atom Family: SPEC
Atom ID: AN-S-5464
Concern:
  Subject: Subject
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
  - AN-S-5464@1
  - AN-S-5464@2
  - AN-S-5464@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Header.Concern.Subject Manifest

## Meaning

The Subject names the concern addressed by the Atom.
Use the name from the Atom’s concern declaration.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5461
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Concern

def subject : PropertyManifest where
  property := ⟨"Subject"⟩
  subject := .owned (.property Atom.Header.concern.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Concern
```
