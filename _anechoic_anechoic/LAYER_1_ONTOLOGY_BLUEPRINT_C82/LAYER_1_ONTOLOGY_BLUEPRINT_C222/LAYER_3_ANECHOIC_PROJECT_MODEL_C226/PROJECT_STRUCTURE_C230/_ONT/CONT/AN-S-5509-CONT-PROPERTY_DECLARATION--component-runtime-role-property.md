---
Atom Family: SPEC
Atom ID: AN-S-5509
Concern:
  Subject: Runtime Role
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
  - AN-S-5509@6
  - AN-S-5509@5
  - AN-S-5509@4
  - AN-S-5509@1
  - AN-S-5509@2
  - AN-S-5509@3
State:
  Status: active
  Version: 7
---

## Summary

Component Runtime Role Property

## Meaning

The Root Runtime starts and manages the system's runtimes.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_declaration_component_parameters_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters

def runtime_role : PropertyDeclaration where
  property := ⟨"Runtime Role"⟩
  authority := "SSOT"
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Execution")
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list ["Root Runtime"])
  }

end Component.Parameters

end Anechoic.Model
```
