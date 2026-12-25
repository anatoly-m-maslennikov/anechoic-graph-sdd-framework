---
Atom Family: SPEC
Atom ID: AN-S-5645
Concern:
  Subject: Status
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

GitHub Workflow Run.Status Manifest

## Meaning

Status records the reported progress state.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def status : PropertyManifest where
  property := ⟨"Status"⟩
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Attempt"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»
```
