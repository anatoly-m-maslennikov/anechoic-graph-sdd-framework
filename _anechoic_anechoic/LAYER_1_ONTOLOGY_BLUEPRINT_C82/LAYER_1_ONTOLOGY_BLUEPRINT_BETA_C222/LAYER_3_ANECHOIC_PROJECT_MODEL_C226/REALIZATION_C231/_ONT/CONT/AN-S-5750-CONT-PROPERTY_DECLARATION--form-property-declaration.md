---
Atom Family: SPEC
Atom ID: AN-S-5750
Concern:
  Subject: Form
  Path: Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C231
  IS_REPLACEMENT_FOR:
  - AN-S-5750@6
  - AN-S-5750@5
  - AN-S-5750@4
  - AN-S-5750@1
  - AN-S-5750@2
  - AN-S-5750@3
State:
  Status: active
  Version: 7
---

## Summary

Form Property Declaration

## Meaning

Form distinguishes a class, function, or method.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_unit_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»

def form : PropertyDeclaration where
  property := ⟨"Form"⟩
  authority := "SSOT"
  subject := .owned (.node unit.ref)
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some (.closed_list ["class", "function", "method"])
  }

end «Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit»

end Anechoic.Model
```
