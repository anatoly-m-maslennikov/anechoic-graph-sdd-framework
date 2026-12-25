---
Atom Family: SPEC
Atom ID: AN-S-5556
Concern:
  Subject: Git Remote-tracking Ref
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
  - AN-S-5556@1
  - AN-S-5556@2
  - AN-S-5556@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Remote-tracking Ref Model Manifest

## Meaning

A Git Remote-tracking Ref records the last known remote branch position in a local repository.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5532
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_remote_tracking_ref : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Remote-tracking Ref"⟩
  properties := ["Repository Location", "Remote Name", "Ref Name", "Commit ID"]
  authority := "SSOT"

def git_remote_tracking_ref_parent : ModelRelationFact :=
  ⟨git_remote_tracking_ref.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
