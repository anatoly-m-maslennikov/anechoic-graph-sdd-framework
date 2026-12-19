---
Atom Family: SPEC
Atom ID: AN-S-5643
Concern:
  Subject: GitHub Workflow Run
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
  - AN-S-5643@4
  - AN-S-5643@1
  - AN-S-5643@2
  - AN-S-5643@3
State:
  Status: active
  Version: 5
---

## Summary

GitHub Workflow Run Model Declaration

## Meaning

A GitHub Workflow Run records an execution of a GitHub Actions workflow. [GitHub](https://docs.github.com/en/rest/actions/workflow-runs)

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

def github_workflow_run : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Workflow Run"⟩
  properties := ["ID", "Repository ID", "Commit ID", "Workflow ID", "Attempt", "Status", "Conclusion"]
  authority := "SSOT"

def github_workflow_run_parent : ModelRelationFact :=
  ⟨github_workflow_run.ref.name, is_narrower_than, github_artifact.ref.name⟩

end Anechoic.Model
```
