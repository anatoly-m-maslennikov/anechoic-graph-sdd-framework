---
Atom Family: SPEC
Atom ID: AN-S-5597
Concern:
  Subject: Title
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Issue
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5597@1
  - AN-S-5597@2
  - AN-S-5597@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Issue.Title Manifest

## Meaning

Title gives the record its displayed name.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5593
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def title : PropertyManifest where
  property := ⟨"Title"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»
```
