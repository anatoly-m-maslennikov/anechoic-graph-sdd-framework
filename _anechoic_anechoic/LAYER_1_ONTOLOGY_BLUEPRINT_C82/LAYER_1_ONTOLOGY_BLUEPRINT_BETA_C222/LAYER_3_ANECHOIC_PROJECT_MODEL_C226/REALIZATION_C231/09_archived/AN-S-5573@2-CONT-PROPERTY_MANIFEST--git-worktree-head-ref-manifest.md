---
Atom Family: SPEC
Atom ID: AN-S-5573
Concern:
  Subject: Head Ref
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
  - AN-S-5573@1
State:
  Status: archived
  Version: 2
---

## Summary

Git Worktree.Head Ref Manifest

## Meaning

Head Ref records the symbolic target of HEAD, including an unborn branch.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Worktree»

def head_ref : PropertyManifest where
  property := ⟨"Head Ref"⟩
  subject := .owned (.node git_worktree.ref)
  after := some ⟨some git_worktree.ref, ["Path"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Worktree»
```
