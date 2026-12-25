---
Atom Family: SPEC
Atom ID: AN-S-5542
Concern:
  Subject: Git Commit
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
  - AN-S-5542@4
  - AN-S-5542@1
  - AN-S-5542@2
  - AN-S-5542@3
State:
  Status: active
  Version: 5
---

## Summary

Git Commit Model Declaration

## Meaning

A Git Commit has one object identity across copies of the same object.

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

def git_commit : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Commit"⟩
  properties := ["Object ID", "Tree ID", "Parent IDs", "Author", "Committer", "Authored At", "Committed At", "Message"]
  authority := "SSOT"

def git_commit_parent : ModelRelationFact :=
  ⟨git_commit.ref.name, is_narrower_than, git_artifact.ref.name⟩

end Anechoic.Model
```
