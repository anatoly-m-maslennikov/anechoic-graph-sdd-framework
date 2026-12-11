---
Atom Family: SPEC
Atom ID: AN-S-5560
Concern:
  Subject: Location
  Path: Graph/Node//Artifact//Git Artifact//Git Repository
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5560@1
  - AN-S-5560@2
  - AN-S-5560@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Repository.Location Manifest

## Meaning

Location identifies this repository by local location or remote address.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5561
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//Git Artifact//Git Repository»

def location : PropertyManifest where
  property := ⟨"Location"⟩
  subject := .owned (.node git_repository.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Repository»
```
