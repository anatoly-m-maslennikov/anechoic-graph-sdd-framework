---
Atom Family: SPEC
Atom ID: AN-S-5518
Concern:
  Subject: Derived Relation Declaration
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Model
    Declaration//Entity Declaration//Relation Declaration
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5518@5
  - AN-S-5518@4
  - AN-S-5518@1
  - AN-S-5518@2
  - AN-S-5518@3
State:
  Status: active
  Version: 6
---

## Summary

Derived Relation Declaration

## Meaning

A Derived Relation Declaration declares a computed Relation or the reverse of an existing Relation.
The declaration supplies its endpoint pairs and derivation.

## Formal Declaration

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_relation_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_specification_declaration_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.AbstractModel Anechoic.RelationModel

def derived_relation_declaration_parent : ModelRelationFact :=
  let parent := entity_declaration_parent.source ++ "//Relation Declaration"
  ⟨parent ++ "//Derived Relation Declaration", is_narrower_than, parent⟩

def relation_declaration_template_id (relation : Anechoic.RelationModel.Relation) : String :=
  if relation.authority == "Derived" then "derived_relation_declaration"
  else "relation_declaration"

end Anechoic.Model
```
