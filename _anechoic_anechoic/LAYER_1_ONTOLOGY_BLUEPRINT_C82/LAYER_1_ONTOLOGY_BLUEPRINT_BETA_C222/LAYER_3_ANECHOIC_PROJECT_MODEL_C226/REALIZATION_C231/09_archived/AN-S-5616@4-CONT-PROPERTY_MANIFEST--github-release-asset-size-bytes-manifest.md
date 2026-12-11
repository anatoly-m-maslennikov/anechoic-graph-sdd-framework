---
Atom Family: SPEC
Atom ID: AN-S-5616
Concern:
  Subject: Size Bytes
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
  - AN-S-5616@1
  - AN-S-5616@2
  - AN-S-5616@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Release Asset.Size Bytes Manifest

## Meaning

Size Bytes measures the size of the asset in bytes.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5612
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def size_bytes : PropertyManifest where
  property := ⟨"Size Bytes"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Name"]⟩
  cardinality := exactly 1
  value := { format := Nat, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»
```
