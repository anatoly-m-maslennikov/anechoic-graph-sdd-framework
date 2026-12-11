---
Atom Family: SPEC
Atom ID: AN-S-5542
Concern:
  Subject: Git Commit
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
  - AN-S-5542@1
  - AN-S-5542@2
  - AN-S-5542@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Commit Model Manifest

## Meaning

A Git Commit has one object identity across copies of the same object.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5532
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_commit : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Commit"⟩
  properties := ["Object ID", "Tree ID", "Parent IDs", "Author", "Committer", "Authored At", "Committed At", "Message"]
  authority := "SSOT"

def git_commit_parent : ModelRelationFact :=
  ⟨git_commit.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
