---
Atom Family: SPEC
Atom ID: AN-S-5620
Concern:
  Subject: Prerelease
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Release
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5620@1
  - AN-S-5620@2
  - AN-S-5620@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Release.Prerelease Manifest

## Meaning

Prerelease records whether this publication is marked as a pre-release.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5619
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def prerelease : PropertyManifest where
  property := ⟨"Prerelease"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Draft"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
