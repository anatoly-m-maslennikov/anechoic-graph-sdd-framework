---
Atom Family: SPEC
Atom ID: AN-S-5534
Concern:
  Subject: Git Branch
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
  - AN-S-5534@1
  - AN-S-5534@2
  - AN-S-5534@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Branch Model Manifest

## Meaning

A Git Branch is a named ref in a local or remote repository.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5532
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_branch : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Branch"⟩
  properties := ["Repository Location", "Ref Name", "Commit ID"]
  authority := "SSOT"

def git_branch_parent : ModelRelationFact :=
  ⟨git_branch.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
