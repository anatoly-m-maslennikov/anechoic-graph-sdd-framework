---
Atom Family: SPEC
Atom ID: AN-S-5504
Concern:
  Subject: Parameters
  Path: Component
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5504@6
  - AN-S-5504@5
  - AN-S-5504@4
  - AN-S-5504@1
  - AN-S-5504@2
  - AN-S-5504@3
State:
  Status: active
  Version: 7
---

## Summary

Component Parameters Property

## Meaning

Parameters groups the Component's ordering, execution, and implementation language.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.node_declaration_component_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component

def parameters : PropertyDeclaration where
  property := ⟨"Parameters"⟩
  authority := "SSOT"
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Parent"]⟩
  cardinality := exactly 1
  value := { cardinality := exactly 0 }

end Component

end Anechoic.Model
```
