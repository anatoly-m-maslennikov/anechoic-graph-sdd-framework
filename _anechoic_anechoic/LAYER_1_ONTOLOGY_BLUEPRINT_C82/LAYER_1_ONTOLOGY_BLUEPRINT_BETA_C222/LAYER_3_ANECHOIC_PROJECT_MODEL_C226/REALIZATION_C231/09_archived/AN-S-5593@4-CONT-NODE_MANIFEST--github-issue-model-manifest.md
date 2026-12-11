---
Atom Family: SPEC
Atom ID: AN-S-5593
Concern:
  Subject: GitHub Issue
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
  - AN-S-5593@1
  - AN-S-5593@2
  - AN-S-5593@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Issue Model Manifest

## Meaning

A GitHub Issue records work tracked in a GitHub repository. [GitHub](https://docs.github.com/en/issues/tracking-your-work-with-issues/about-issues)

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5577
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def github_issue : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Issue"⟩
  properties := ["ID", "Repository ID", "Number", "Title", "State", "Body"]
  authority := "SSOT"

def github_issue_parent : ModelRelationFact :=
  ⟨github_issue.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
