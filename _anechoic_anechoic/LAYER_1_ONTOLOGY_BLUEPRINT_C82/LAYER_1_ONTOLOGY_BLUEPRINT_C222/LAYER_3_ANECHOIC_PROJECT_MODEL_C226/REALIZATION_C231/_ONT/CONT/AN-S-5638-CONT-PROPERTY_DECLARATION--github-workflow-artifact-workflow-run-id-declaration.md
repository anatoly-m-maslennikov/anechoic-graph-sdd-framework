---
Atom Family: SPEC
Atom ID: AN-S-5638
Concern:
  Subject: Workflow Run ID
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
  - AN-S-5638@7
  - AN-S-5638@6
  - AN-S-5638@5
  - AN-S-5638@4
  - AN-S-5638@1
  - AN-S-5638@2
  - AN-S-5638@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Workflow Artifact.Workflow Run ID Declaration

## Meaning

Workflow Run ID identifies the run that produced the artifact.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_workflow_artifact_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def workflow_run_id : PropertyDeclaration where
  property := ⟨"Workflow Run ID"⟩
  authority := "SSOT"
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

end Anechoic.Model
```
