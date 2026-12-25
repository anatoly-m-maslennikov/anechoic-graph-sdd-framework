---
Atom Family: SPEC
Atom ID: AN-S-5572
Concern:
  Subject: Head Commit ID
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
  - AN-S-5572@1
State:
  Status: archived
  Version: 2
---

## Summary

Git Worktree.Head Commit ID Manifest

## Meaning

Head Commit ID identifies the commit resolved by HEAD when available.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def head_commit_id : PropertyManifest where
  property := ⟨"Head Commit ID"⟩
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Head Ref"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»
```
