---
Atom Family: SPEC
Atom ID: AN-S-5644
Concern:
  Subject: Repository ID
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5644@7
  - AN-S-5644@6
  - AN-S-5644@5
  - AN-S-5644@4
  - AN-S-5644@1
  - AN-S-5644@2
  - AN-S-5644@3
State:
  Status: active
  Version: 8
---

## Summary

GitHub Workflow Run.Repository ID Declaration

## Meaning

Repository ID identifies the hosting repository.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_workflow_run_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

def repository_id : PropertyDeclaration where
  property := ⟨"Repository ID"⟩
  authority := "SSOT"
  subject := .owned (.node github_workflow_run.ref)
  after := some ⟨some github_workflow_run.ref, ["ID"]⟩
  cardinality := exactly 1
  value := {
    format := Nat
    cardinality := exactly 1
    rule := some positive_nat
  }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Workflow Run»

end Anechoic.Model
```
