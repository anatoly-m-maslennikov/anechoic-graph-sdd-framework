---
Atom Family: SPEC
Atom ID: AN-S-5575
Concern:
  Subject: Path
  Path: Graph/Node//Artifact//Git Artifact//Git Worktree
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5575@1
State:
  Status: archived
  Version: 2
---

## Summary

Git Worktree.Path Manifest

## Meaning

Path is the location of the Worktree.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def path : PropertyManifest where
  property := ⟨"Path"⟩
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Repository Location"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»
```
