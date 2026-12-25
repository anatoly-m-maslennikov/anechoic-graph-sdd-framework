---
Atom Family: SPEC
Atom ID: AN-S-5619
Concern:
  Subject: GitHub Release
  Path: Graph/Node//Artifact//GitHub Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5619@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Release Model Manifest

## Meaning

A GitHub Release describes a publication based on a Git tag. [GitHub](https://docs.github.com/en/rest/releases/releases)

## Formal Manifest

```lean
def github_release : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Release"⟩
  properties := ["ID", "Repository ID", "Tag Name", "Title", "Draft", "Prerelease", "Published At"]
  authority := "SSOT"

def github_release_parent : ModelRelationFact :=
  ⟨github_release.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
