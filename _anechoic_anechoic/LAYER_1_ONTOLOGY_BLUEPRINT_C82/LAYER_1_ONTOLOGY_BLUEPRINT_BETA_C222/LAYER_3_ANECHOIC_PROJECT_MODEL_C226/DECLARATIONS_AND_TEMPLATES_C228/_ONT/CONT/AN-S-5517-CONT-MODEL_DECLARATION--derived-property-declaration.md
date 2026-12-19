---
Atom Family: SPEC
Atom ID: AN-S-5517
Concern:
  Subject: Derived Property Declaration
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Model
    Declaration//Entity Declaration//Property Pattern Declaration//Property Declaration
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5517@6
  - AN-S-5517@5
  - AN-S-5517@4
  - AN-S-5517@1
  - AN-S-5517@2
  - AN-S-5517@3
State:
  Status: active
  Version: 7
---

## Summary

Derived Property Declaration

## Meaning

A Derived Property Declaration owns one Property with Authority Derived.
It declares the direct owner, format, cardinalities, and a formula that produces a value of the declared format.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_specification_declaration_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def derived_property_declaration_parent : ModelRelationFact :=
  ⟨property_declaration_template_parent.source ++ "//Derived Property Declaration", is_narrower_than,
    property_declaration_template_parent.source⟩

def property_declaration_template_id (property : PropertyDeclaration) : String :=
  if property.authority == "Derived" then "derived_property_declaration"
  else "property_declaration"

end Anechoic.Model
```
