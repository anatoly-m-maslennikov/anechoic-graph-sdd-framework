---
Atom Family: SPEC
Atom ID: AN-S-5442
Concern:
  Subject: Viewpoint
  Path: Atom.Header.Directive.Project Config
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5442@5
  - AN-S-5442@4
  - AN-S-5442@1
  - AN-S-5442@2
  - AN-S-5442@3
State:
  Status: archived
  Version: 6
---

## Summary

Atom.Header.Context.Project Config.Viewpoint Manifest

## Meaning

Viewpoint identifies the Project Config's perspective.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5441
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header.Directive.«Project Config»

def viewpoint : PropertyManifest where
  property := ⟨"Viewpoint"⟩
  subject := .owned (.property Atom.Header.Directive.project_config.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Header.Directive.«Project Config»
```
