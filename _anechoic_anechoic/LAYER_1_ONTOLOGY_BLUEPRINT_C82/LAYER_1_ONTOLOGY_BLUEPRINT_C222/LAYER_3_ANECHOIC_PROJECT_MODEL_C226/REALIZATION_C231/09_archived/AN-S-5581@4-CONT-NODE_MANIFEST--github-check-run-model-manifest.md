---
Atom Family: SPEC
Atom ID: AN-S-5581
Concern:
  Subject: GitHub Check Run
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
  - AN-S-5581@1
  - AN-S-5581@2
  - AN-S-5581@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Check Run Model Manifest

## Meaning

A GitHub Check Run records an automated check on a Git commit. [GitHub](https://docs.github.com/en/rest/checks/runs)

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5577
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def github_check_run : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Check Run"⟩
  properties := ["ID", "Repository ID", "Commit ID", "Name", "Status", "Conclusion"]
  authority := "SSOT"

def github_check_run_parent : ModelRelationFact :=
  ⟨github_check_run.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
