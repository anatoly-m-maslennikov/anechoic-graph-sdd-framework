---
Atom Family: SPEC
Atom ID: AN-S-5494
Concern:
  Subject: Execution
  Path: Component.Parameters
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5494@8
  - AN-S-5494@7
  - AN-S-5494@6
  - AN-S-5494@5
  - AN-S-5494@4
  - AN-S-5494@1
  - AN-S-5494@2
  - AN-S-5494@3
State:
  Status: active
  Version: 9
---

## Summary

Execution Property Declaration

## Meaning

In-Process Components share a process. A Process Component owns one process. A Multi-Process Component coordinates multiple child processes.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_declaration_component_parameters_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters

def execution : PropertyDeclaration where
  property := ⟨"Execution"⟩
  authority := "SSOT"
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Order")
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list ["In-Process", "Process", "Multi-Process"])
  }

end Component.Parameters

end Anechoic.Model
```
