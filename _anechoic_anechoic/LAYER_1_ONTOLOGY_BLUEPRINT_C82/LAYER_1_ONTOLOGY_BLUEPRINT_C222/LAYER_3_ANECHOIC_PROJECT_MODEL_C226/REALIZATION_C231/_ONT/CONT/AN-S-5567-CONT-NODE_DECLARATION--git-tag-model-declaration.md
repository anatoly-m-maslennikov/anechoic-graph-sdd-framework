---
Atom Family: SPEC
Atom ID: AN-S-5567
Concern:
  Subject: Git Tag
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
  - AN-S-5567@4
  - AN-S-5567@1
  - AN-S-5567@2
  - AN-S-5567@3
State:
  Status: active
  Version: 5
---

## Summary

Git Tag Model Declaration

## Meaning

A Git Tag is a named Git ref. An annotated tag also has a tag object.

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

def git_tag : Node where
  ref := ⟨git_artifact.ref.name ++ "//Git Tag"⟩
  properties := ["Repository Location", "Ref Name", "Target Object ID", "Tag Object ID"]
  authority := "SSOT"

def git_tag_parent : ModelRelationFact :=
  ⟨git_tag.ref.name, is_narrower_than, git_artifact.ref.name⟩

end Anechoic.Model
```
