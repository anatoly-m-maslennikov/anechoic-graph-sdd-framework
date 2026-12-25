---
Atom Family: SPEC
Atom ID: AN-S-5597
Concern:
  Subject: Title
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
  - AN-S-5597@6
  - AN-S-5597@5
  - AN-S-5597@4
  - AN-S-5597@1
  - AN-S-5597@2
  - AN-S-5597@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Issue.Title Declaration

## Meaning

Title gives the record its displayed name.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_issue_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

def title : PropertyDeclaration where
  property := ⟨"Title"⟩
  authority := "SSOT"
  subject := .owned (.node github_issue.ref)
  after := some ⟨some github_issue.ref, ["Number"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Issue»

end Anechoic.Model
```
