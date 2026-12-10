---
Atom Family: SPEC
Atom ID: AN-S-5643
Concern:
  Subject: GitHub Workflow Run
  Path: Graph/Node//Artifact//GitHub Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5643@1
State:
  Status: archived
  Version: 2
---

## Summary

GitHub Workflow Run Model Manifest

## Meaning

A GitHub Workflow Run records an execution of a GitHub Actions workflow. [GitHub](https://docs.github.com/en/rest/actions/workflow-runs)

## Formal Manifest

```lean
def github_workflow_run : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Workflow Run"⟩
  properties := ["ID", "Repository ID", "Commit ID", "Workflow ID", "Attempt", "Status", "Conclusion"]
  authority := "SSOT"

def github_workflow_run_parent : ModelRelationFact :=
  ⟨github_workflow_run.ref.name, is_narrower_than, github_artifact.ref.name⟩
```
