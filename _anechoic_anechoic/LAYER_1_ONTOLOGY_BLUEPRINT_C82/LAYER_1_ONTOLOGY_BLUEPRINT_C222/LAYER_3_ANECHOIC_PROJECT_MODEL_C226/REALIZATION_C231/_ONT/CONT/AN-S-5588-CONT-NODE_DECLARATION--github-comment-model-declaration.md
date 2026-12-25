---
Atom Family: SPEC
Atom ID: AN-S-5588
Concern:
  Subject: GitHub Comment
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
  - AN-S-5588@4
  - AN-S-5588@1
  - AN-S-5588@2
  - AN-S-5588@3
State:
  Status: active
  Version: 5
---

## Summary

GitHub Comment Model Declaration

## Meaning

A GitHub Comment is posted in an issue or pull request conversation, or on a pull request diff. [Conversation](https://docs.github.com/en/rest/issues/comments) · [Diff](https://docs.github.com/en/rest/pulls/comments)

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

def github_comment : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Comment"⟩
  properties := ["ID", "Repository ID", "Kind", "Subject Number", "Body"]
  authority := "SSOT"

def github_comment_parent : ModelRelationFact :=
  ⟨github_comment.ref.name, is_narrower_than, github_artifact.ref.name⟩

end Anechoic.Model
```
