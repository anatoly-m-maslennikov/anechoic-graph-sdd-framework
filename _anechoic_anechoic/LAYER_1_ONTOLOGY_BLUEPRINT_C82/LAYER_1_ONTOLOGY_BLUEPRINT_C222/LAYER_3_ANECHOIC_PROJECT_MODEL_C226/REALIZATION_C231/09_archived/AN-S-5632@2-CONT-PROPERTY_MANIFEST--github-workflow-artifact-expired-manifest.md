---
Atom Family: SPEC
Atom ID: AN-S-5632
Concern:
  Subject: Expired
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5632@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Workflow Artifact.Expired Manifest

## Meaning

Expired records whether GitHub reports the artifact as expired.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def expired : PropertyManifest where
  property := ⟨"Expired"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Size Bytes"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»
```
