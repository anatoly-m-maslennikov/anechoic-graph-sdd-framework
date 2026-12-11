---
Atom Family: SPEC
Atom ID: AN-S-5589
Concern:
  Subject: Repository ID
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
  - AN-S-5589@1
  - AN-S-5589@2
  - AN-S-5589@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Comment.Repository ID Manifest

## Meaning

Repository ID identifies the hosting repository.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5588
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»
```
