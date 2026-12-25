---
Atom Family: SPEC
Atom ID: AN-S-5610
Concern:
  Subject: Download URL
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5610@1
  - AN-S-5610@2
  - AN-S-5610@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Release Asset.Download URL Manifest

## Meaning

Download URL is the asset's reported download address.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5612
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def download_url : PropertyManifest where
  property := ⟨"Download URL"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Size Bytes"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»
```
