---
Atom Family: SPEC
Atom ID: AN-S-5587
Concern:
  Subject: Kind
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Comment
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5587@6
  - AN-S-5587@5
  - AN-S-5587@4
  - AN-S-5587@1
  - AN-S-5587@2
  - AN-S-5587@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Comment.Kind Declaration

## Meaning

Kind distinguishes conversation comments from review comments.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_comment_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def kind : PropertyDeclaration where
  property := ⟨"Kind"⟩
  authority := "SSOT"
  subject := .owned (.node github_comment.ref)
  after := some ⟨some github_comment.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list ["Conversation", "Review"])
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

end Anechoic.Model
```
