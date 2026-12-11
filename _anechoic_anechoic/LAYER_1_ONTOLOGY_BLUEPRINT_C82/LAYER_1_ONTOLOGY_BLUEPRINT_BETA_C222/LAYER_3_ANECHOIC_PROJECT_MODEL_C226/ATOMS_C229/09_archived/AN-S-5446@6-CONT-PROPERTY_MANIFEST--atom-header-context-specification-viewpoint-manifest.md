---
Atom Family: SPEC
Atom ID: AN-S-5446
Concern:
  Subject: Viewpoint
  Path: Atom.Header.Directive.Specification
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5446@5
  - AN-S-5446@4
  - AN-S-5446@1
  - AN-S-5446@2
  - AN-S-5446@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.Context.Specification.Viewpoint Manifest

## Meaning

Viewpoint identifies the Specification's perspective.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5444
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Directive.Specification

def viewpoint : PropertyManifest where
  property := ⟨"Viewpoint"⟩
  subject := .owned (.property Atom.Header.Directive.specification.ref)
  after := some (Atom.Header.Directive.specification.ref.child "Tier")
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Directive.Specification
```
