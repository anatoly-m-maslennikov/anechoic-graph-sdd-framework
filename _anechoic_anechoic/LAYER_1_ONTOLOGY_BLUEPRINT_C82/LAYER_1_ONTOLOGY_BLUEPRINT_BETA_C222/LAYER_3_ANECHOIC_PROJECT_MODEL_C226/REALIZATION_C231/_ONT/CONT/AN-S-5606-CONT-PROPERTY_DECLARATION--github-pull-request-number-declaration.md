---
Atom Family: SPEC
Atom ID: AN-S-5606
Concern:
  Subject: Number
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5606@7
  - AN-S-5606@6
  - AN-S-5606@5
  - AN-S-5606@4
  - AN-S-5606@1
  - AN-S-5606@2
  - AN-S-5606@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Pull Request.Number Declaration

## Meaning

Number identifies the record within its GitHub repository.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_pull_request_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def number : PropertyDeclaration where
  property := ⟨"Number"⟩
  authority := "SSOT"
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

end Anechoic.Model
```
