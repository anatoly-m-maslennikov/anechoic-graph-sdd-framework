---
Atom Family: SPEC
Atom ID: AN-S-5563
Concern:
  Subject: Message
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
  - AN-S-5563@1
  - AN-S-5563@2
  - AN-S-5563@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Stash.Message Manifest

## Meaning

Message carries the stash description when available.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5564
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Stash»

def message : PropertyManifest where
  property := ⟨"Message"⟩
  subject := .owned (.node git_stash.ref)
  after := some ⟨some git_stash.ref, ["Commit ID"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Stash»
```
