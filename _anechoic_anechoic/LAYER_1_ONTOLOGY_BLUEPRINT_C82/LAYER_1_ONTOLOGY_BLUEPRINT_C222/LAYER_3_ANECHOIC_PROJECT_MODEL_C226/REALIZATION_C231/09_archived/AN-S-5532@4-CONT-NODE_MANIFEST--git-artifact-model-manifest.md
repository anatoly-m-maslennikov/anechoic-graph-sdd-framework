---
Atom Family: SPEC
Atom ID: AN-S-5532
Concern:
  Subject: Git Artifact
  Path: Graph/Node//Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5532@1
  - AN-S-5532@2
  - AN-S-5532@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Artifact Model Manifest

## Meaning

Git Artifacts represent repository history, named refs, or local working state. [Git data model](https://git-scm.com/docs/gitdatamodel)

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5433
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//Git Artifact"⟩
  properties := []
  authority := "SSOT"

def git_artifact_parent : ModelRelationFact :=
  ⟨git_artifact.ref.name, is_narrower_than, artifact.ref.name⟩
```
