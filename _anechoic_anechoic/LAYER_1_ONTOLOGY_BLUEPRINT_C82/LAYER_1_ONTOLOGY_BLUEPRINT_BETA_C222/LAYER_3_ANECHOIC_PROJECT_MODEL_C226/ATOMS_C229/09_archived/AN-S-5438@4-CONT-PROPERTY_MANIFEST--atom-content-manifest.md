---
Atom Family: SPEC
Atom ID: AN-S-5438
Concern:
  Subject: Content
  Path: Atom
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5438@1
  - AN-S-5438@2
  - AN-S-5438@3
State:
  Status: archived
  Version: 4
---

## Summary

Atom.Content Manifest

## Meaning

Content holds the body of an Atom.
Its nested Properties carry the values.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5473
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace Atom

def content : PropertyManifest where
  property := ⟨"Content"⟩
  subject := .owned (.node atom.ref)
  after := some ⟨some atom.ref, ["Header"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom
```
