---
Atom Family: SPEC
Atom ID: AN-S-5625
Concern:
  Subject: Body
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
  - AN-S-5625@1
  - AN-S-5625@2
  - AN-S-5625@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Review.Body Manifest

## Meaning

Body carries the text of the record.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5628
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Commit ID"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»
```
