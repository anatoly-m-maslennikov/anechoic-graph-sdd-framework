---
Atom Family: SPEC
Atom ID: AN-S-5577
Concern:
  Subject: GitHub Artifact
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
  - AN-S-5577@1
  - AN-S-5577@2
  - AN-S-5577@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Artifact Model Manifest

## Meaning

GitHub Artifacts represent records owned by GitHub's collaboration and delivery services.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5433
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def github_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//GitHub Artifact"⟩
  properties := []
  authority := "SSOT"

def github_artifact_parent : ModelRelationFact :=
  ⟨github_artifact.ref.name, is_narrower_than, artifact.ref.name⟩
```
