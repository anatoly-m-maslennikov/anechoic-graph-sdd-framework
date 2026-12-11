---
Atom Family: SPEC
Atom ID: AN-S-5440
Concern:
  Subject: Asset
  Path: Atom.Header.Authoring
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5440@4
  - AN-S-5440@1
  - AN-S-5440@2
  - AN-S-5440@3
State:
  Status: archived
  Version: 5
---

## Summary

Atom.Header.Context.Asset Manifest

## Meaning

Asset groups Context Properties for that role.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5465
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Authoring

def asset : PropertyManifest where
  property := ⟨"Asset"⟩
  subject := .owned (.property Atom.Header.authoring.ref)
  after := some (Atom.Header.authoring.ref.child "Ticket")
  value := { cardinality := exactly 0 }

end Atom.Header.Authoring
```
