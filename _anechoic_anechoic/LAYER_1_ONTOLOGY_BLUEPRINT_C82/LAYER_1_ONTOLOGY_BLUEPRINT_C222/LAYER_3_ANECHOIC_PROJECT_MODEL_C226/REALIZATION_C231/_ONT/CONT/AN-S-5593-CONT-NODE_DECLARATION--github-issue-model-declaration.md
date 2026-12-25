---
Atom Family: SPEC
Atom ID: AN-S-5593
Concern:
  Subject: GitHub Issue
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
  - AN-S-5593@4
  - AN-S-5593@1
  - AN-S-5593@2
  - AN-S-5593@3
State:
  Status: active
  Version: 5
---

## Summary

GitHub Issue Model Declaration

## Meaning

A GitHub Issue records work tracked in a GitHub repository. [GitHub](https://docs.github.com/en/issues/tracking-your-work-with-issues/about-issues)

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

def github_issue : Node where
  ref := ⟨github_artifact.ref.name ++ "//GitHub Issue"⟩
  properties := ["ID", "Repository ID", "Number", "Title", "State", "Body"]
  authority := "SSOT"

def github_issue_parent : ModelRelationFact :=
  ⟨github_issue.ref.name, is_narrower_than, github_artifact.ref.name⟩

end Anechoic.Model
```
