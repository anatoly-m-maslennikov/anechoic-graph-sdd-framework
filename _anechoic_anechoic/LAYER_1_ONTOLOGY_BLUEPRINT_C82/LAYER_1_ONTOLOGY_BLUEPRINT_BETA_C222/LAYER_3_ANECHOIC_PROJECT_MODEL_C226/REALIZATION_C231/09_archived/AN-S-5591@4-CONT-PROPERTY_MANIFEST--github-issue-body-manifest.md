---
Atom Family: SPEC
Atom ID: AN-S-5591
Concern:
  Subject: Body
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
  - AN-S-5591@1
  - AN-S-5591@2
  - AN-S-5591@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Issue.Body Manifest

## Meaning

Body carries the text of the record.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5593
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["State"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»
```
