---
Atom Family: SPEC
Atom ID: AN-S-5635
Concern:
  Subject: Name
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
  - AN-S-5635@1
  - AN-S-5635@2
  - AN-S-5635@3
State:
  Status: archived
  Version: 4
---

## Summary

GitHub Workflow Artifact.Name Manifest

## Meaning

Name identifies the Artifact within the Workflow Run.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5431
import Anechoic.Atoms.AN_S_5634
import Anechoic.Atoms.AN_S_5822
import Anechoic.Atoms.AN_S_5824
namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def name : PropertyManifest where
  property := ⟨"Name"⟩
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Workflow Run ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»
```
