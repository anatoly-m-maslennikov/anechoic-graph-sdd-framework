---
Atom Family: SPEC
Atom ID: AN-S-5635
Concern:
  Subject: Name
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
  - AN-S-5635@6
  - AN-S-5635@5
  - AN-S-5635@4
  - AN-S-5635@1
  - AN-S-5635@2
  - AN-S-5635@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Workflow Artifact.Name Declaration

## Meaning

Name identifies the Artifact within the Workflow Run.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_workflow_artifact_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def name : PropertyDeclaration where
  property := ⟨"Name"⟩
  authority := "SSOT"
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Workflow Run ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

end Anechoic.Model
```
