---
Atom Family: SPEC
Atom ID: AN-S-5623
Concern:
  Subject: Tag Name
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
  - AN-S-5623@1
  - AN-S-5623@2
  - AN-S-5623@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Release.Tag Name Manifest

## Meaning

Tag Name names the associated Git tag.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5619
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Release»

def tag_name : PropertyManifest where
  property := ⟨"Tag Name"⟩
  subject := .owned (.node github_release.ref)
  after := some ⟨some github_release.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Release»
```
