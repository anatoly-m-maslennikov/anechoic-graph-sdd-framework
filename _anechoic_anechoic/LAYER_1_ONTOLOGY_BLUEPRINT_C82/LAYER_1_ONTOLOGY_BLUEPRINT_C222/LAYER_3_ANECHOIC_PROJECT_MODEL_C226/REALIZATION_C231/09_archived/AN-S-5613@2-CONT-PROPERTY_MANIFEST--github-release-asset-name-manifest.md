---
Atom Family: SPEC
Atom ID: AN-S-5613
Concern:
  Subject: Name
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5613@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Release Asset.Name Manifest

## Meaning

Name is the asset filename.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Release ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»
```
