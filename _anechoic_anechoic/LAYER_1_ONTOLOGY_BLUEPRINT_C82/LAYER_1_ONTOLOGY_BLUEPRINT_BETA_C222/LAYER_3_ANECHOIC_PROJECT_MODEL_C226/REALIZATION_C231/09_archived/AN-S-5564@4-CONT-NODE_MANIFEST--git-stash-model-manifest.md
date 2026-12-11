---
Atom Family: SPEC
Atom ID: AN-S-5564
Concern:
  Subject: Git Stash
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
  - AN-S-5564@1
  - AN-S-5564@2
  - AN-S-5564@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Stash Model Manifest

## Meaning

A Git Stash identifies a saved working state in a local repository.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5532
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_stash : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Stash"⟩
  properties := ["Repository Location", "Selector", "Commit ID", "Message"]
  authority := "SSOT"

def git_stash_parent : ModelRelationFact :=
  ⟨git_stash.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
