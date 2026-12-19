---
Atom Family: SPEC
Atom ID: AN-S-5602
Concern:
  Subject: Head Repository ID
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
  - AN-S-5602@7
  - AN-S-5602@6
  - AN-S-5602@5
  - AN-S-5602@4
  - AN-S-5602@1
  - AN-S-5602@2
  - AN-S-5602@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Pull Request.Head Repository ID Declaration

## Meaning

Head Repository ID identifies the source repository when available.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_pull_request_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

def head_repository_id : PropertyDeclaration where
  property := ⟨"Head Repository ID"⟩
  authority := "SSOT"
  subject := .owned (.node github_pull_request.ref)
  after := some ⟨some github_pull_request.ref, ["Head Branch"]⟩
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Pull Request»

end Anechoic.Model
```
