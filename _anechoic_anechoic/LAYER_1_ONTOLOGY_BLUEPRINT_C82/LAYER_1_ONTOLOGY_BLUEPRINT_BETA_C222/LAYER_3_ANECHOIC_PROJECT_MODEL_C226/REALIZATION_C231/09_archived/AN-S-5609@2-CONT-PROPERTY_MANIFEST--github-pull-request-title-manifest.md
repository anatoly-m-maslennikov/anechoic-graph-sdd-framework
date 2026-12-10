---
Atom Family: SPEC
Atom ID: AN-S-5609
Concern:
  Subject: Title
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
  - AN-S-5609@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Pull Request.Title Manifest

## Meaning

Title gives the record its displayed name.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def title : PropertyManifest where
  property := ⟨"Title"⟩
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»
```
