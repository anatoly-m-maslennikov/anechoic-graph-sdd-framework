---
Atom Family: SPEC
Atom ID: AN-S-5546
Concern:
  Subject: Entry Paths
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
  - AN-S-5546@1
State:
  Status: archived
  Version: 2
---

## Summary

Git Index.Entry Paths Manifest

## Meaning

Entry Paths list the paths observed in the Index, including paths that have no staged change.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//Git Artifact//Git Index»

def entry_paths : PropertyManifest where
  property := ⟨"Entry Paths"⟩
  subject := .owned (.node git_index.ref)
  after := some ⟨some git_index.ref, ["Worktree Path"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := ⟨0, none⟩, authority := some "SSOT" }

end «Graph/Node//Artifact//Git Artifact//Git Index»
```
