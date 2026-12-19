---
Atom Family: SPEC
Atom ID: AN-S-5634
Concern:
  Subject: GitHub Workflow Artifact
  Path: Graph/Node//Artifact//GitHub Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5634@4
  - AN-S-5634@1
  - AN-S-5634@2
  - AN-S-5634@3
State:
  Status: active
  Version: 5
---

## Summary

GitHub Workflow Artifact Model Declaration

## Meaning

A GitHub Workflow Artifact contains files retained by a Workflow Run. [GitHub](https://docs.github.com/en/rest/actions/artifacts)

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_artifact_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def github_workflow_artifact : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Workflow Artifact"⟩
  properties := ["ID", "Repository ID", "Workflow Run ID", "Name", "Size Bytes", "Expired"]
  authority := "SSOT"

def github_workflow_artifact_parent : ModelRelationFact :=
  ⟨github_workflow_artifact.ref.name, is_narrower_than, github_artifact.ref.name⟩

end Anechoic.Model
```
