---
Atom Family: SPEC
Atom ID: AN-S-5631
Concern:
  Subject: State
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
  - AN-S-5631@6
  - AN-S-5631@5
  - AN-S-5631@4
  - AN-S-5631@1
  - AN-S-5631@2
  - AN-S-5631@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Review.State Declaration

## Meaning

State is the reported Review state.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_review_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def state : PropertyDeclaration where
  property := ⟨"State"⟩
  authority := "SSOT"
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Pull Request Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

end Anechoic.Model
```
