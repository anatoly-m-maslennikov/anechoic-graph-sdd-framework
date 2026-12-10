---
Atom Family: SPEC
Atom ID: AN-S-5620
Concern:
  Subject: Prerelease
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
  - AN-S-5620@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Release.Prerelease Manifest

## Meaning

Prerelease records whether this publication is marked as a pre-release.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def prerelease : PropertyManifest where
  property := ⟨"Prerelease"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Draft"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
