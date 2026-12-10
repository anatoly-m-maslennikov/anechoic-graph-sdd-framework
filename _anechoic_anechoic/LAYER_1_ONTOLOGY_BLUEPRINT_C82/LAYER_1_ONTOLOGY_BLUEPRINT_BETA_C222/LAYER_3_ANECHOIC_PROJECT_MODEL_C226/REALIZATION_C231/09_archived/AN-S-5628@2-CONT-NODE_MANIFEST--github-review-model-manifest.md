---
Atom Family: SPEC
Atom ID: AN-S-5628
Concern:
  Subject: GitHub Review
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
  - AN-S-5628@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Review Model Manifest

## Meaning

A GitHub Review records a review decision and optional feedback on a pull request. [GitHub](https://docs.github.com/en/rest/pulls/reviews)

## Formal Manifest

```lean
def github_review : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Review"⟩
  properties := ["ID", "Repository ID", "Pull Request Number", "State", "Commit ID", "Body"]
  authority := "SSOT"

def github_review_parent : ModelRelationFact :=
  ⟨github_review.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
