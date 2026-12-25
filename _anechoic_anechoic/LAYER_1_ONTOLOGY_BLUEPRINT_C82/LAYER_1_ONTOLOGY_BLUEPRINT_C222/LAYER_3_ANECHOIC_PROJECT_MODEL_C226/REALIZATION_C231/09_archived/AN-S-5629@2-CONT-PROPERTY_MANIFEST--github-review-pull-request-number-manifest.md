---
Atom Family: SPEC
Atom ID: AN-S-5629
Concern:
  Subject: Pull Request Number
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
  - AN-S-5629@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Review.Pull Request Number Manifest

## Meaning

Pull Request Number identifies the reviewed pull request in the repository.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def pull_request_number : PropertyManifest where
  property := ⟨"Pull Request Number"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»
```
