---
Atom Family: SPEC
Atom ID: AN-S-5626
Concern:
  Subject: Commit ID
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
  - AN-S-5626@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Review.Commit ID Manifest

## Meaning

Commit ID identifies the reviewed revision when available.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def commit_id : PropertyManifest where
  property := ⟨"Commit ID"⟩
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["State"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»
```
