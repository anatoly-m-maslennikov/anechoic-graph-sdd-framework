---
Atom Family: SPEC
Atom ID: AN-S-5588
Concern:
  Subject: GitHub Comment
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
  - AN-S-5588@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Comment Model Manifest

## Meaning

A GitHub Comment is posted in an issue or pull request conversation, or on a pull request diff. [Conversation](https://docs.github.com/en/rest/issues/comments) · [Diff](https://docs.github.com/en/rest/pulls/comments)

## Formal Manifest

```lean
def github_comment : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Comment"⟩
  properties := ["ID", "Repository ID", "Kind", "Subject Number", "Body"]
  authority := "SSOT"

def github_comment_parent : ModelRelationFact :=
  ⟨github_comment.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
