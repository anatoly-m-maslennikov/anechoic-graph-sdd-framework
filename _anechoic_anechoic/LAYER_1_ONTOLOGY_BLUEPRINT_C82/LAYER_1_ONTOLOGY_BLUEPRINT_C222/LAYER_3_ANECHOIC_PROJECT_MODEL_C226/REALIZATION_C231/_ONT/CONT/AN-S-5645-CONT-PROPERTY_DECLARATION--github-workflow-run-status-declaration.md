---
Atom Family: SPEC
Atom ID: AN-S-5645
Concern:
  Subject: Status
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
  - AN-S-5645@6
  - AN-S-5645@5
  - AN-S-5645@4
  - AN-S-5645@1
  - AN-S-5645@2
  - AN-S-5645@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Workflow Run.Status Declaration

## Meaning

Status records the reported progress state.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_workflow_run_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def status : PropertyDeclaration where
  property := ⟨"Status"⟩
  authority := "SSOT"
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["Attempt"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

end Anechoic.Model
```
