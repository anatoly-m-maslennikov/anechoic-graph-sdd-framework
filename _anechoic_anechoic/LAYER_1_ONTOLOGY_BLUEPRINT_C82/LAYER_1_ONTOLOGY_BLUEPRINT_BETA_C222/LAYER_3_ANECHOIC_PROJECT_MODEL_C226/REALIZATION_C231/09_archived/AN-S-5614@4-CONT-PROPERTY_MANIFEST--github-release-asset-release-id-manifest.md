---
Atom Family: SPEC
Atom ID: AN-S-5614
Concern:
  Subject: Release ID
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
  - AN-S-5614@1
  - AN-S-5614@2
  - AN-S-5614@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Release Asset.Release ID Manifest

## Meaning

Release ID identifies the Release that owns the asset.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5612
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»

def release_id : PropertyManifest where
  property := ⟨"Release ID"⟩
  subject := .owned (.node github_release_asset.ref)
  after := some ⟨some github_release_asset.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release Asset»
```
