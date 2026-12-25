---
Atom Family: SPEC
Atom ID: AN-S-5592
Concern:
  Subject: ID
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
  - AN-S-5592@5
  - AN-S-5592@4
  - AN-S-5592@1
  - AN-S-5592@2
  - AN-S-5592@3
State:
  Status: archived
  Version: 6
---

## Summary

GitHub Issue.ID Manifest

## Meaning

ID is the numeric GitHub identifier for this record.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_issue_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node github_issue.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

end Anechoic.Model
```
