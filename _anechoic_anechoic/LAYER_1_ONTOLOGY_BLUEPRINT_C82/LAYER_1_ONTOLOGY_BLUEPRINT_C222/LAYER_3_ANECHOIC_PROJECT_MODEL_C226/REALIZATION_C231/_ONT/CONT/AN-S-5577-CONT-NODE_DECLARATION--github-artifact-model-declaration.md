---
Atom Family: SPEC
Atom ID: AN-S-5577
Concern:
  Subject: GitHub Artifact
  Path: Graph/Node//Artifact
  Relation: IS_NARROWER_THAN
Context:
  Template: node_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5577@4
  - AN-S-5577@1
  - AN-S-5577@2
  - AN-S-5577@3
State:
  Status: active
  Version: 5
---

## Summary

GitHub Artifact Model Declaration

## Meaning

GitHub Artifacts represent records owned by GitHub's collaboration and delivery services.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.node_declaration_artifact_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_property_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def github_artifact : Node where
  ref := ⟨artifact.ref.name ++ "//GitHub Artifact"⟩
  properties := []
  authority := "SSOT"

def github_artifact_parent : ModelRelationFact :=
  ⟨github_artifact.ref.name, is_narrower_than, artifact.ref.name⟩

end Anechoic.Model
```
