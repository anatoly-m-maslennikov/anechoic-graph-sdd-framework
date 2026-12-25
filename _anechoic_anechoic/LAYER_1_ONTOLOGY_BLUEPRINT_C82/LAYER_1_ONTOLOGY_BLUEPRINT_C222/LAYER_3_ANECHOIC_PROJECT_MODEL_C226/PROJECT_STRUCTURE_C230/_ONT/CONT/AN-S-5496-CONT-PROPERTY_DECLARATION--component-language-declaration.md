---
Atom Family: SPEC
Atom ID: AN-S-5496
Concern:
  Subject: Language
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
  - AN-S-5496@6
  - AN-S-5496@5
  - AN-S-5496@4
  - AN-S-5496@1
  - AN-S-5496@2
  - AN-S-5496@3
State:
  Status: active
  Version: 7
---

## Summary

Component Language Declaration

## Meaning

Language lists the implementation languages of a Component.
It accepts any language name. Components with no implementation can omit it.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.property_declaration_component_parameters_property
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component.Parameters

def language : PropertyDeclaration where
  property := ⟨"Language"⟩
  authority := "SSOT"
  subject := .owned (.property Component.parameters.ref)
  after := some (Component.parameters.ref.child "Runtime Role")
  value := { format := String, cardinality := ⟨1, none⟩ }

end Component.Parameters

end Anechoic.Model
```
