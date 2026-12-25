---
Atom Family: SPEC
Atom ID: AN-S-5549
Concern:
  Subject: Worktree Path
  Path: Graph/Node//Artifact//Git Artifact//Git Index
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5549@1
State:
  Status: archived
  Version: 2
---

## Summary

Git Index.Worktree Path Manifest

## Meaning

Worktree Path identifies the Worktree whose Index this is.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def worktree_path : PropertyManifest where
  property := ⟨"Worktree Path"⟩
  subject := .owned (.node git_index.ref)
  after := some ⟨some git_index.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Index»
```
