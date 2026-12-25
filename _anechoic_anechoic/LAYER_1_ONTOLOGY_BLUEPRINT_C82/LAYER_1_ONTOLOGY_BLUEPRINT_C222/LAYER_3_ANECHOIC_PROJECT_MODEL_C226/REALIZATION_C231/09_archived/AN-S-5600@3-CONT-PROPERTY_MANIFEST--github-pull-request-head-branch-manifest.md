---
Atom Family: SPEC
Atom ID: AN-S-5600
Concern:
  Subject: Head Branch
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5600@1
  - AN-S-5600@2
State:
  Status: archived
  Version: 3
---

## Summary

GitHub Pull Request.Head Branch Manifest

## Meaning

Head Branch identifies the source branch.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5605
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def head_branch : PropertyManifest where
  property := ⟨"Head Branch"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Base Branch"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
