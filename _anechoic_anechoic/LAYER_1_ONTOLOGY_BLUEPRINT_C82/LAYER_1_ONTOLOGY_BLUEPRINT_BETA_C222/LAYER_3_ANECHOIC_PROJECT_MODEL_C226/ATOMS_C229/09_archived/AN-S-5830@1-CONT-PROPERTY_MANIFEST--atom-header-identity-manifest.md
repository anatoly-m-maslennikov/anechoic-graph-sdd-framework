---
Atom Family: SPEC
Atom ID: AN-S-5830
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
State:
  Status: archived
  Version: 1
---

## Summary

Atom.Header.Identity Manifest

## Meaning

Identity groups the Node kind, Role, and Atom ID.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5469
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header

def identity : PropertyManifest where
  property := ⟨"Identity"⟩
  subject := .owned (.property Atom.header.ref)
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom.Header
```
