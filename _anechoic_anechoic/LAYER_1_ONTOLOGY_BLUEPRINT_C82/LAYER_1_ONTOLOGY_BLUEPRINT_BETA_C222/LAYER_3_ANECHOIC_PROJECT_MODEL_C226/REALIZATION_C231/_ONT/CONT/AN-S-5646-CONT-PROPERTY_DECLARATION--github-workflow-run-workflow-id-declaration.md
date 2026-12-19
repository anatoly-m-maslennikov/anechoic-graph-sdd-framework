---
Atom Family: SPEC
Atom ID: AN-S-5646
Concern:
  Subject: Workflow ID
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5646@7
  - AN-S-5646@6
  - AN-S-5646@5
  - AN-S-5646@4
  - AN-S-5646@1
  - AN-S-5646@2
  - AN-S-5646@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Workflow Run.Workflow ID Declaration

## Meaning

Workflow ID identifies the Actions workflow that ran.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_workflow_run_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def workflow_id : PropertyDeclaration where
  property := ⟨"Workflow ID"⟩
  authority := "SSOT"
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Commit ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

end Anechoic.Model
```
