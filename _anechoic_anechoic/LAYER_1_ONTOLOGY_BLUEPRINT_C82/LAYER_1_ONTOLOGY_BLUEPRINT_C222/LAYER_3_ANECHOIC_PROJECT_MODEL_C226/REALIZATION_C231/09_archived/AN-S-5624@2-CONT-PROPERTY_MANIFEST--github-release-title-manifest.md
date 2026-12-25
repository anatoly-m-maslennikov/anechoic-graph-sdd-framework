---
Atom Family: SPEC
Atom ID: AN-S-5624
Concern:
  Subject: Title
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Release
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5624@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Release.Title Manifest

## Meaning

Title gives the Release its displayed name when supplied.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def title : PropertyManifest where
  property := ⟨"Title"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Tag Name"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
