---
Atom Family: SPEC
Atom ID: AN-S-5532
Concern:
  Subject: Git Artifact
  Path: Graph/Node//Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5532@4
  - AN-S-5532@1
  - AN-S-5532@2
  - AN-S-5532@3
State:
  Status: active
  Version: 5
---

## Summary

Git Artifact Model Manifest

## Meaning

Git Artifacts represent repository history, named refs, or local working state. [Git data model](https://git-scm.com/docs/gitdatamodel)

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.node_manifest_artifact_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def git_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//Git Artifact"⟩
  properties := []
  authority := "SSOT"

def git_artifact_parent : ModelRelationFact :=
  ⟨git_artifact.ref.name, is_narrower_than, artifact.ref.name⟩

end Anechoic.Model
```
