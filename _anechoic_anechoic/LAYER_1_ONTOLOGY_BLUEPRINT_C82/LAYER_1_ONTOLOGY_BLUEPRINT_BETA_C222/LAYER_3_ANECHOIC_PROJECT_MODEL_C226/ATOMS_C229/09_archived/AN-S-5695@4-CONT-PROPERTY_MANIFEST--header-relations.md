---
Atom Family: SPEC
Atom ID: AN-S-5695
Concern:
  Subject: Relations
  Path: Atom.Header
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5695@1
  - AN-S-5695@2
  - AN-S-5695@3
State:
  Status: archived
  Version: 4
---

## Summary

Header.Relations

## Meaning

Every Atom groups its Relation references under Header.Relations.
IS_CONTAINED_BY names its Component container. IS_CHILD_OF names its parent Atom. Supply one or both.
The Relation catalog supplies other permitted keys and their rules.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5469
import Anechoic.Atoms.AN_S_5824
namespace Atom.Header

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.property Atom.header.ref)
  after := some (Atom.header.ref.child "Context")
  cardinality := exactly 1
  child_names := some .relation_catalog
  value := { cardinality := exactly 0 }

end Atom.Header
```
