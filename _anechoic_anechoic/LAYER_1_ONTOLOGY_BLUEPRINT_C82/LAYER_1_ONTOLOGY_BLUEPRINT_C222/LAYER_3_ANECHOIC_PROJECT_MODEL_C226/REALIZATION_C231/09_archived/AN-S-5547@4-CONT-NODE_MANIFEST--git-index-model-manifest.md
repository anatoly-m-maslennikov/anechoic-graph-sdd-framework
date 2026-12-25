---
Atom Family: SPEC
Atom ID: AN-S-5547
Concern:
  Subject: Git Index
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
  - AN-S-5547@1
  - AN-S-5547@2
  - AN-S-5547@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Index Model Manifest

## Meaning

A Git Index records the paths and staged contents for a Worktree.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5532
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_index : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Index"⟩
  properties := ["Repository Location", "Worktree Path", "Entry Paths"]
  authority := "SSOT"

def git_index_parent : ModelRelationFact :=
  ⟨git_index.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
