---
Atom Family: SPEC
Atom ID: AN-S-5567
Concern:
  Subject: Git Tag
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
  - AN-S-5567@1
  - AN-S-5567@2
  - AN-S-5567@3
State:
  Status: archived
  Version: 4
---

## Summary

Git Tag Model Manifest

## Meaning

A Git Tag is a named Git ref. An annotated tag also has a tag object.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5532
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def git_tag : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Tag"⟩
  properties := ["Repository Location", "Ref Name", "Target Object ID", "Tag Object ID"]
  authority := "SSOT"

def git_tag_parent : ModelRelationFact :=
  ⟨git_tag.ref.name, is_narrower_than, git_artifact.ref.name⟩
```
