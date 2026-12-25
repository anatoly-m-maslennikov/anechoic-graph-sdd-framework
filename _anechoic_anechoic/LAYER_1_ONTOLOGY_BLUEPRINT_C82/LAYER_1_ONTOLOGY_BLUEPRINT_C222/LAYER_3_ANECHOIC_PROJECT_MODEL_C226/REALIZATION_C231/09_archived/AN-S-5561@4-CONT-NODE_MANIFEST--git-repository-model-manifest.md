---
Atom Family: SPEC
Atom ID: AN-S-5561
Concern:
  Subject: Git Repository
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
  - AN-S-5561@1
  - AN-S-5561@2
  - AN-S-5561@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Repository Model Manifest

## Meaning

A Git Repository has its own object and ref storage. Its location identifies a local repository or remote.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5532
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_repository : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Repository"⟩
  properties := ["Location"]
  authority := "SSOT"

def git_repository_parent : ModelRelationFact :=
  ⟨git_repository.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
