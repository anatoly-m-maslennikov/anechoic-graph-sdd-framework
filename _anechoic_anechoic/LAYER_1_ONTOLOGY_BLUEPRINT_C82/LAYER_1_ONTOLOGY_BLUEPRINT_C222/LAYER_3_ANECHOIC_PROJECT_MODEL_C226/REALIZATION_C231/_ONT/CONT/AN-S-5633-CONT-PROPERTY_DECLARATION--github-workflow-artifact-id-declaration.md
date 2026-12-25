---
Atom Family: SPEC
Atom ID: AN-S-5633
Concern:
  Subject: ID
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5633@7
  - AN-S-5633@6
  - AN-S-5633@5
  - AN-S-5633@4
  - AN-S-5633@1
  - AN-S-5633@2
  - AN-S-5633@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Workflow Artifact.ID Declaration

## Meaning

ID is the numeric GitHub identifier for this record.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_workflow_artifact_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def id : PropertyDeclaration where
  property := ⟨"ID"⟩
  authority := "SSOT"
  subject := .owned (.node github_workflow_artifact.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

end Anechoic.Model
```
