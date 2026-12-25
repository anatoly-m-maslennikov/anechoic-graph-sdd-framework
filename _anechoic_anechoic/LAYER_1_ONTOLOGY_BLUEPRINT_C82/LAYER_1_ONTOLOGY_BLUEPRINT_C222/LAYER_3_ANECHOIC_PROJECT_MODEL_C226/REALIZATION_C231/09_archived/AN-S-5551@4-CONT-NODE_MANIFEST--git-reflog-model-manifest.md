---
Atom Family: SPEC
Atom ID: AN-S-5551
Concern:
  Subject: Git Reflog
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
  - AN-S-5551@1
  - AN-S-5551@2
  - AN-S-5551@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Reflog Model Manifest

## Meaning

A Git Reflog records changes to a ref in a local repository.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5532
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_reflog : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Reflog"⟩
  properties := ["Repository Location", "Ref Name", "Worktree Path"]
  authority := "SSOT"

def git_reflog_parent : ModelRelationFact :=
  ⟨git_reflog.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
