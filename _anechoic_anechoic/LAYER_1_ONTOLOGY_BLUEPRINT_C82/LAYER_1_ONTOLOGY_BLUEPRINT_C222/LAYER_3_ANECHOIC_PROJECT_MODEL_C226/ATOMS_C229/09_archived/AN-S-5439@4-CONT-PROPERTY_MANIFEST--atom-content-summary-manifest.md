---
Atom Family: SPEC
Atom ID: AN-S-5439
Concern:
  Subject: Summary
  Path: Atom.Content
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5439@1
  - AN-S-5439@2
  - AN-S-5439@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Content.Summary Manifest

## Meaning

Summary gives the Atom a short name.
A Draft may omit it. Later statuses require a Summary that supplies a filename slug.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5438
import Anechoic.Atoms.AN_S_5824
namespace Atom.Content

def summary : PropertyManifest where
  property := ⟨"Summary"⟩
  subject := .owned (.property Atom.content.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end Atom.Content
```
