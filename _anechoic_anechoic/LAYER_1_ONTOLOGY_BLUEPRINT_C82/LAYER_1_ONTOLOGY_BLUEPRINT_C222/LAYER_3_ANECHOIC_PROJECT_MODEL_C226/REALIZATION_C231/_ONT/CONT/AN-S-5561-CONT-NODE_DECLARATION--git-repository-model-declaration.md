---
Atom Family: SPEC
Atom ID: AN-S-5561
Concern:
  Subject: Git Repository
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
  - AN-S-5561@4
  - AN-S-5561@1
  - AN-S-5561@2
  - AN-S-5561@3
State:
  Status: active
  Version: 5
---

## Summary

Git Repository Model Declaration

## Meaning

A Git Repository has its own object and ref storage. Its location identifies a local repository or remote.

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

def git_repository : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Repository"⟩
  properties := ["Location"]
  authority := "SSOT"

def git_repository_parent : ModelRelationFact :=
  ⟨git_repository.ref.name, is_narrower_than, git_artifact.ref.name⟩

end Anechoic.Model
```
