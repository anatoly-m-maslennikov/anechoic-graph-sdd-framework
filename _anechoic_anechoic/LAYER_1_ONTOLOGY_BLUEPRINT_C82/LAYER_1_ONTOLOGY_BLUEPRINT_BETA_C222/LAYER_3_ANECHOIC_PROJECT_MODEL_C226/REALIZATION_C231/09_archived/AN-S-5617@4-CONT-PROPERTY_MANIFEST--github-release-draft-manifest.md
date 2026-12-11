---
Atom Family: SPEC
Atom ID: AN-S-5617
Concern:
  Subject: Draft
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
  - AN-S-5617@1
  - AN-S-5617@2
  - AN-S-5617@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Release.Draft Manifest

## Meaning

Draft records whether the item is a draft.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5619
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def draft : PropertyManifest where
  property := ⟨"Draft"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Title"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
