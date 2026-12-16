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
  - AN-S-5597@6
  - AN-S-5597@5
  - AN-S-5597@4
  - AN-S-5597@1
  - AN-S-5597@2
  - AN-S-5597@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Issue.Title Manifest

## Meaning

Title gives the record its displayed name.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_issue_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def title : PropertyManifest where
  property := ⟨"Title"⟩
  authority := "SSOT"
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

end Anechoic.Model
```
