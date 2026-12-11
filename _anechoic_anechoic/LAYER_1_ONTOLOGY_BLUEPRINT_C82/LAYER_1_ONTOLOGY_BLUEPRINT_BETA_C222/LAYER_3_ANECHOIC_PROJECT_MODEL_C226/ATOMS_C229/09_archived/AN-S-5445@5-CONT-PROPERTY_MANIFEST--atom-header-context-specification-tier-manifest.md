---
Atom Family: SPEC
Atom ID: AN-S-5445
Concern:
  Subject: Tier
  Path: Atom.Header.Authoring.Specification
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5445@4
  - AN-S-5445@1
  - AN-S-5445@2
  - AN-S-5445@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom.Header.Context.Specification.Tier Manifest

## Meaning

Tier is an integer on a Specification. The Template can narrow its values.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5444
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Authoring.Specification

def tier : PropertyManifest where
  property := ⟨"Tier"⟩
  subject := .owned (.property Atom.Header.Authoring.specification.ref)
  value := { format := Int, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Authoring.Specification
```
