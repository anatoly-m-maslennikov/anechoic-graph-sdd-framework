---
Atom Family: SPEC
Atom ID: AN-S-5631
Concern:
  Subject: State
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Review
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5631@1
  - AN-S-5631@2
State:
  Status: archived
  Version: 3
---

## Summary

GitHub Review.State Manifest

## Meaning

State is the reported Review state.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5628
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Pull Request Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»
```
