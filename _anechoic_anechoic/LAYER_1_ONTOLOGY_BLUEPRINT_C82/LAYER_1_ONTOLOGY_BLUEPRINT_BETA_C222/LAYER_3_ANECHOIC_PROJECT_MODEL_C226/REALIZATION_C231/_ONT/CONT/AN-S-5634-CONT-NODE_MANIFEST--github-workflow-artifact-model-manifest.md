---
Atom Family: SPEC
Atom ID: AN-S-5634
Concern:
  Subject: GitHub Workflow Artifact
  Path: Graph/Node//Artifact//GitHub Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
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

GitHub Workflow Artifact Model Manifest

## Meaning

A GitHub Workflow Artifact contains files retained by a Workflow Run. [GitHub](https://docs.github.com/en/rest/actions/artifacts)

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_github_artifact_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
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
