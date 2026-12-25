---
Atom Family: SPEC
Atom ID: AN-S-5582
Concern:
  Subject: Name
  Path: Graph/Node//Artifact//GitHub Artifact//GitHub Check Run
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5582@6
  - AN-S-5582@5
  - AN-S-5582@4
  - AN-S-5582@1
  - AN-S-5582@2
  - AN-S-5582@3
State:
  Status: active
  Version: 7
---

## Summary

GitHub Check Run.Name Declaration

## Meaning

Name identifies the reported check.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_github_check_run_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

def name : PropertyDeclaration where
  property := ⟨"Name"⟩
  authority := "SSOT"
  subject := .owned (.node github_check_run.ref)
  after := some ⟨some github_check_run.ref, ["Commit ID"]⟩
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//GitHub Artifact//GitHub Check Run»

end Anechoic.Model
```
