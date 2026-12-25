---
Atom Family: SPEC
Atom ID: AN-S-5547
Concern:
  Subject: Git Index
  Path: Graph/Node//Artifact//Git Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5547@4
  - AN-S-5547@1
  - AN-S-5547@2
  - AN-S-5547@3
State:
  Status: active
  Version: 5
---

## Summary

Git Index Model Declaration

## Meaning

A Git Index records the paths and staged contents for a Worktree.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_git_artifact_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def git_index : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Index"⟩
  properties := ["Repository Location", "Worktree Path", "Entry Paths"]
  authority := "SSOT"

def git_index_parent : ModelRelationFact :=
  ⟨git_index.ref.name, is_narrower_than, git_artifact.ref.name⟩

end Anechoic.Model
```
