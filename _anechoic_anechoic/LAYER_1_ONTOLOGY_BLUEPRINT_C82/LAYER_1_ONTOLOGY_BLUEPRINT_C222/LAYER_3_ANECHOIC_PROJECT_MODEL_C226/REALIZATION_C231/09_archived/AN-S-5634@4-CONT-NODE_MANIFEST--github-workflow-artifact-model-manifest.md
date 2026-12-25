---
Atom Family: SPEC
Atom ID: AN-S-5634
Concern:
  Subject: GitHub Workflow Artifact
  Path: Graph/Node//Artifact//GitHub Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5634@1
  - AN-S-5634@2
  - AN-S-5634@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Workflow Artifact Model Manifest

## Meaning

A GitHub Workflow Artifact contains files retained by a Workflow Run. [GitHub](https://docs.github.com/en/rest/actions/artifacts)

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5577
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def github_workflow_artifact : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Workflow Artifact"⟩
  properties := ["ID", "Repository ID", "Workflow Run ID", "Name", "Size Bytes", "Expired"]
  authority := "SSOT"

def github_workflow_artifact_parent : ModelRelationFact :=
  ⟨github_workflow_artifact.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
