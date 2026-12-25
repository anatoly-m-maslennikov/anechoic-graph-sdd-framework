---
Atom Family: SPEC
Atom ID: AN-S-5629
Concern:
  Subject: Pull Request Number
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
  - AN-S-5629@7
  - AN-S-5629@6
  - AN-S-5629@5
  - AN-S-5629@4
  - AN-S-5629@1
  - AN-S-5629@2
  - AN-S-5629@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Review.Pull Request Number Declaration

## Meaning

Pull Request Number identifies the reviewed pull request in the repository.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_review_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

def pull_request_number : PropertyDeclaration where
  property := ⟨"Pull Request Number"⟩
  authority := "SSOT"
  subject := .owned (.node github_review.ref)
  after := some ⟨some github_review.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Review»

end Anechoic.Model
```
