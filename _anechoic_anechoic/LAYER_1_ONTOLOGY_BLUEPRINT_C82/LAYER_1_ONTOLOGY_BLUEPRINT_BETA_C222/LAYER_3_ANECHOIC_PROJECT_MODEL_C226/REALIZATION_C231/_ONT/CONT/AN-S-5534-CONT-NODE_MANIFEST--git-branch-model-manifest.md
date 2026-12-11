---
Atom Family: SPEC
Atom ID: AN-S-5534
Concern:
  Subject: Git Branch
  Path: Graph/Node//Artifact//Git Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5534@4
  - AN-S-5534@1
  - AN-S-5534@2
  - AN-S-5534@3
State:
  Status: active
  Version: 5
---

## Summary

Git Branch Model Manifest

## Meaning

A Git Branch is a named ref in a local or remote repository.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_manifest_git_artifact_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_property_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def git_branch : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Branch"⟩
  properties := ["Repository Location", "Ref Name", "Commit ID"]
  authority := "SSOT"

def git_branch_parent : ModelRelationFact :=
  ⟨git_branch.ref.name, is_narrower_than, git_artifact.ref.name⟩

end Anechoic.Model
```
