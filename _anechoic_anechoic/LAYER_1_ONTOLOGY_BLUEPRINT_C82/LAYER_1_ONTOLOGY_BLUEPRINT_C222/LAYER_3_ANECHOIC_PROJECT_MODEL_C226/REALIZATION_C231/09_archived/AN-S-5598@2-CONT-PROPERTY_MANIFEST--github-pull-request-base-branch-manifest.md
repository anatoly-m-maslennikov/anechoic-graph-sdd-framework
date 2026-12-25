---
Atom Family: SPEC
Atom ID: AN-S-5598
Concern:
  Subject: Base Branch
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
  - AN-S-5598@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Pull Request.Base Branch Manifest

## Meaning

Base Branch identifies the destination branch.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def base_branch : PropertyManifest where
  property := ⟨"Base Branch"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Draft"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
