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
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Issue.Body Manifest

## Meaning

Body carries the text of the record.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def body : PropertyManifest where
  property := ⟨"Body"⟩
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["State"]⟩
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»
```
