---
Atom Family: SPEC
Atom ID: AN-S-5582
Concern:
  Subject: Name
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Check Run
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5582@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Check Run.Name Manifest

## Meaning

Name identifies the reported check.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node github_check_run.ref)
  after := some ⟨some github_check_run.ref, ["Commit ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»
```
