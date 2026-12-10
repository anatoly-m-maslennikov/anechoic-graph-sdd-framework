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
State:
  Status: archived
  Version: 3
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
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
namespace Atom

def content : PropertyManifest where
  property := ⟨"Content"⟩
  subject := .owned (.node atom.ref)
  after := some ⟨some atom.ref, ["Header"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Atom
```
