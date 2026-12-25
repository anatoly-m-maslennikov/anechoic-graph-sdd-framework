---
Atom Family: SPEC
Atom ID: AN-S-5585
Concern:
  Subject: Body
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Comment
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5585@1
  - AN-S-5585@2
  - AN-S-5585@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Comment.Body Manifest

## Meaning

Body carries the comment text.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5588
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Subject Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»
```
