---
Atom Family: SPEC
Atom ID: AN-S-5574
Concern:
  Subject: Git Worktree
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
  - AN-S-5574@4
  - AN-S-5574@1
  - AN-S-5574@2
  - AN-S-5574@3
State:
  Status: active
  Version: 5
---

## Summary

Git Worktree Model Manifest

## Meaning

A Git Worktree is a checked-out working tree associated with a local repository.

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

def git_worktree : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Worktree"⟩
  properties := ["Repository Location", "Path", "Head Ref", "Head Commit ID"]
  authority := "SSOT"

def git_worktree_parent : ModelRelationFact :=
  ⟨git_worktree.ref.name, is_narrower_than, git_artifact.ref.name⟩

end Anechoic.Model
```
