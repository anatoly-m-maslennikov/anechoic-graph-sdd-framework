---
Atom Family: SPEC
Atom ID: AN-S-5626
Concern:
  Subject: Commit ID
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Review
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5626@6
  - AN-S-5626@5
  - AN-S-5626@4
  - AN-S-5626@1
  - AN-S-5626@2
  - AN-S-5626@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Review.Commit ID Declaration

## Meaning

Commit ID identifies the reviewed revision when available.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_declaration_git_object_id_format_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_review_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def commit_id : PropertyDeclaration where
  property := ⟨"Commit ID"⟩
  authority := "SSOT"
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["State"]⟩
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.predicate (fun value => is_git_object_id value = true) (fun _ => inferInstance))
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

end Anechoic.Model
```
