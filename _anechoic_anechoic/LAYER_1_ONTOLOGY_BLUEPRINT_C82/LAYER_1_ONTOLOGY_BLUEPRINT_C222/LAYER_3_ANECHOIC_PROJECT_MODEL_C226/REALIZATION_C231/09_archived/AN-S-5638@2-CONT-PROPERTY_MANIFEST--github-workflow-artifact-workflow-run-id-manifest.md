---
Atom Family: SPEC
Atom ID: AN-S-5638
Concern:
  Subject: Workflow Run ID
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
  - AN-S-5638@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Workflow Artifact.Workflow Run ID Manifest

## Meaning

Workflow Run ID identifies the run that produced the artifact.

## Formal Manifest

```lean
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def workflow_run_id : PropertyManifest where
  property := ⟨"Workflow Run ID"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some (.predicate (fun value => 0 < value) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»
```
