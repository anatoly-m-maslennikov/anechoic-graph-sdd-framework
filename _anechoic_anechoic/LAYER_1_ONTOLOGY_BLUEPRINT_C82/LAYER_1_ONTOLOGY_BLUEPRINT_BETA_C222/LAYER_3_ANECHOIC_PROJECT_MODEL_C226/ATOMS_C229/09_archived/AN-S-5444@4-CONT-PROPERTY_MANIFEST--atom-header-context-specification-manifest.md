---
Atom Family: SPEC
Atom ID: AN-S-5444
Concern:
  Subject: Specification
  Path: Atom.Header.Context
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5444@1
  - AN-S-5444@2
  - AN-S-5444@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Header.Context.Specification Manifest

## Meaning

Specification groups Context Properties for that role.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5465
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Context

def specification : PropertyManifest where
  property := ⟨"Specification"⟩
  subject := .owned (.property Atom.Header.context.ref)
  after := some (Atom.Header.context.ref.child "Template")
  value := { cardinality := exactly 0 }

end Atom.Header.Context
```
