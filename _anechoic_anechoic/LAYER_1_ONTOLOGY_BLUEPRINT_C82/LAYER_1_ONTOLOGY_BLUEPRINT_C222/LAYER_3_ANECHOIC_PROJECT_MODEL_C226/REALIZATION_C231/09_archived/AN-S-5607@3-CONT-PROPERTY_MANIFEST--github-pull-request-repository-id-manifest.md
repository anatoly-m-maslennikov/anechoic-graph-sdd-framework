---
Atom Family: SPEC
Atom ID: AN-S-5607
Concern:
  Subject: Repository ID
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
  - AN-S-5607@1
  - AN-S-5607@2
State:
  Status: archived
  Version: 3
---

## Summary

GitHub Pull Request.Repository ID Manifest

## Meaning

Repository ID identifies the hosting repository.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5605
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def repository_id : PropertyManifest where
  property := ⟨"Repository ID"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
