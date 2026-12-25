---
Atom Family: SPEC
Atom ID: AN-S-5586
Concern:
  Subject: ID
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
  - AN-S-5586@7
  - AN-S-5586@6
  - AN-S-5586@5
  - AN-S-5586@4
  - AN-S-5586@1
  - AN-S-5586@2
  - AN-S-5586@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Comment.ID Declaration

## Meaning

ID is the numeric GitHub identifier for this record.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_comment_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

def id : PropertyDeclaration where
  property := ⟨"ID"⟩
  authority := "SSOT"
  subject := .owned (.node github_comment.ref)
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Comment»

end Anechoic.Model
```
