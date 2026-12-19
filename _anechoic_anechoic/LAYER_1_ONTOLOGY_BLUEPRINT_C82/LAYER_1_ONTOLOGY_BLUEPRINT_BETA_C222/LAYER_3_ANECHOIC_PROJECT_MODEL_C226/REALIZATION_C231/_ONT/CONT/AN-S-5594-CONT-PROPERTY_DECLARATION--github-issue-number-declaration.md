---
Atom Family: SPEC
Atom ID: AN-S-5594
Concern:
  Subject: Number
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Issue
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5594@7
  - AN-S-5594@6
  - AN-S-5594@5
  - AN-S-5594@4
  - AN-S-5594@1
  - AN-S-5594@2
  - AN-S-5594@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Issue.Number Declaration

## Meaning

Number identifies the record within its GitHub repository.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_issue_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def number : PropertyDeclaration where
  property := ⟨"Number"⟩
  authority := "SSOT"
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Repository ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

end Anechoic.Model
```
