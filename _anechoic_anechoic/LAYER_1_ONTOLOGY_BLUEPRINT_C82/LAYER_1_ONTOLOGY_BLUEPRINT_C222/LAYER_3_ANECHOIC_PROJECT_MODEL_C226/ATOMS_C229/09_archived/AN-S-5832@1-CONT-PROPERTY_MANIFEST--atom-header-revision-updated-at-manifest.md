---
Atom Family: SPEC
Atom ID: AN-S-5832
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

Atom.Header.Revision.updated_at Manifest

## Meaning

An Atom revision can record when it was last updated.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5470
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Revision

def updated_at : PropertyManifest where
  property := ⟨"updated_at"⟩
  subject := .owned (.property Atom.Header.revision.ref)
  after := some (Atom.Header.revision.ref.child "version")
  cardinality := ⟨0, some 1⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Revision
```
