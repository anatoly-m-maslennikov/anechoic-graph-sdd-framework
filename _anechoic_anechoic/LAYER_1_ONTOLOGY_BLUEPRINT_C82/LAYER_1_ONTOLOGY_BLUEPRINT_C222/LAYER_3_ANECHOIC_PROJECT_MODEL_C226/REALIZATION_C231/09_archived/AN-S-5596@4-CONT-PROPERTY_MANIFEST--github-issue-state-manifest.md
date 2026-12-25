---
Atom Family: SPEC
Atom ID: AN-S-5596
Concern:
  Subject: State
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
  - AN-S-5596@1
  - AN-S-5596@2
  - AN-S-5596@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Issue.State Manifest

## Meaning

State records whether the item is open or closed.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5593
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def state : PropertyManifest where
  property := ⟨"State"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Title"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.closed_list ["open", "closed"])
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»
```
