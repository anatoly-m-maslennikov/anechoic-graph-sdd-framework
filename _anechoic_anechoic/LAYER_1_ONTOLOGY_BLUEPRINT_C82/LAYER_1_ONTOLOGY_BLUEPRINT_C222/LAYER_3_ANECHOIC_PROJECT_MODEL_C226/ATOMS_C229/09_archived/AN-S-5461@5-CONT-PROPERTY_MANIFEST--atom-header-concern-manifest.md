---
Atom Family: SPEC
Atom ID: AN-S-5461
Concern:
  Subject: Concern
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
  - AN-S-5461@4
  - AN-S-5461@1
  - AN-S-5461@2
  - AN-S-5461@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom.Header.Concern Manifest

## Meaning

Concern identifies what the Atom addresses.
Its own Properties carry the subject, path, and relation.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5469
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header

def concern : PropertyManifest where
  property := ⟨"Concern"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Identity")
  value := { cardinality := exactly 0 }

end Atom.Header
```
