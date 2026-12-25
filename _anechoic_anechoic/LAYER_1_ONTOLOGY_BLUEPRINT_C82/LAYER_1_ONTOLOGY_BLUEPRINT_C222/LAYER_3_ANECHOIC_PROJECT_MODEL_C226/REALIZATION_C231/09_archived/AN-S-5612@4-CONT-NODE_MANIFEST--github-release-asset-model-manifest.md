---
Atom Family: SPEC
Atom ID: AN-S-5612
Concern:
  Subject: GitHub Release Asset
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
  - AN-S-5612@1
  - AN-S-5612@2
  - AN-S-5612@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Release Asset Model Manifest

## Meaning

A GitHub Release Asset is a downloadable file attached to a GitHub Release. [GitHub](https://docs.github.com/en/rest/releases/assets)

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5577
import Anechoic.Atoms.AN_S_5664
import Anechoic.Atoms.AN_S_5686
import Anechoic.Atoms.AN_S_5795
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5823
def github_release_asset : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Release Asset"⟩
  properties := ["ID", "Repository ID", "Release ID", "Name", "Size Bytes", "Download URL"]
  authority := "SSOT"

def github_release_asset_parent : ModelRelationFact :=
  ⟨github_release_asset.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
