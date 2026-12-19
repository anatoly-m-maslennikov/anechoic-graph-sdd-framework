---
Atom Family: SPEC
Atom ID: AN-S-5632
Concern:
  Subject: Expired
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
  - AN-S-5632@6
  - AN-S-5632@5
  - AN-S-5632@4
  - AN-S-5632@1
  - AN-S-5632@2
  - AN-S-5632@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Workflow Artifact.Expired Declaration

## Meaning

Expired records whether GitHub reports the artifact as expired.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_workflow_artifact_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

def expired : PropertyDeclaration where
  property := ⟨"Expired"⟩
  authority := "SSOT"
  subject := .owned (.node github_workflow_artifact.ref)
  after := some ⟨some github_workflow_artifact.ref, ["Size Bytes"]⟩
  cardinality := exactly 1
  value := { format := Bool, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Artifact»

end Anechoic.Model
```
