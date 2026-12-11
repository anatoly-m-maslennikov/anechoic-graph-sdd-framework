---
Atom Family: SPEC
Atom ID: AN-S-5466
Concern:
  Subject: Template
  Path: Atom.Header.Context
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5466@1
  - AN-S-5466@2
  - AN-S-5466@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Header.Context.Template Manifest

## Meaning

Template names the template applied to the Atom.
The template determines its sections.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5465
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Context

def template : PropertyManifest where
  property := ⟨"Template"⟩
  subject := .owned (.property Atom.Header.context.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Context
```
