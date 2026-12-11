---
Atom Family: SPEC
Atom ID: AN-S-5566
Concern:
  Subject: Selector
  Path: Graph/Node//Artifact//Git Artifact//Git Stash
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5566@1
  - AN-S-5566@2
  - AN-S-5566@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Stash.Selector Manifest

## Meaning

Selector is the stash reference at the observed repository state.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5564
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def selector : PropertyManifest where
  property := ⟨"Selector"⟩
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Stash»
```
