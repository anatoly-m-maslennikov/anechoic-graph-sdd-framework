---
Atom Family: SPEC
Atom ID: AN-S-5574
Concern:
  Subject: Git Worktree
  Path: Graph/Node//Artifact//Git Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5574@1
  - AN-S-5574@2
  - AN-S-5574@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Worktree Model Manifest

## Meaning

A Git Worktree is a checked-out working tree associated with a local repository.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5532
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_worktree : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Worktree"⟩
  properties := ["Repository Location", "Path", "Head Ref", "Head Commit ID"]
  authority := "SSOT"

def git_worktree_parent : ModelRelationFact :=
  ⟨git_worktree.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
