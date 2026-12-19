---
Atom Family: SPEC
Atom ID: AN-S-5605
Concern:
  Subject: GitHub Pull Request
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
  - AN-S-5605@4
  - AN-S-5605@1
  - AN-S-5605@2
  - AN-S-5605@3
State:
  Status: active
  Version: 5
---

## Summary

GitHub Pull Request Model Declaration

## Meaning

A GitHub Pull Request proposes integrating a head into a base branch. [GitHub](https://docs.github.com/en/rest/pulls/pulls)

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

def github_pull_request : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Pull Request"⟩
  properties := ["ID", "Repository ID", "Number", "Title", "State", "Draft", "Base Branch", "Head Branch", "Head Repository ID", "Head Commit ID", "Merged At"]
  authority := "SSOT"

def github_pull_request_parent : ModelRelationFact :=
  ⟨github_pull_request.ref.name, is_narrower_than, github_artifact.ref.name⟩

end Anechoic.Model
```
