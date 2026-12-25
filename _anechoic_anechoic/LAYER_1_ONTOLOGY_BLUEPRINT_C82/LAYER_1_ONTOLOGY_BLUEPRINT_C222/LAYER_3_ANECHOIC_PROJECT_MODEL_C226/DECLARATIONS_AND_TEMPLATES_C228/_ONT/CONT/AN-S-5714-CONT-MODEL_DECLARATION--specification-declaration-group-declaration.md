---
Atom Family: SPEC
Atom ID: AN-S-5714
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5714@5
  - AN-S-5714@4
  - AN-S-5714@1
  - AN-S-5714@2
  - AN-S-5714@3
State:
  Status: active
  Version: 6
---

## Summary

Specification Declaration Group Declaration

## Meaning

Structure Declarations define Components and API Endpoints.
Model Declarations define ontology entities and their rules.

Each formal section of a Declaration shall be self-sufficient. The section
shall identify what it declares and explicitly reference the formal
declarations it depends on. Resolve a parent reference by the parent
entity's identifier. The Atom header, filing path, and prose shall
supply no facts required to interpret the formal section.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_specification_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def spec_declaration_parent : ModelRelationFact :=
  ⟨spec_atom_parent.source ++ "//Declaration", is_narrower_than, spec_atom_parent.source⟩

def structure_declaration_parent : ModelRelationFact :=
  ⟨spec_declaration_parent.source ++ "//Structure Declaration", is_narrower_than, spec_declaration_parent.source⟩

def model_declaration_parent : ModelRelationFact :=
  ⟨spec_declaration_parent.source ++ "//Model Declaration", is_narrower_than, spec_declaration_parent.source⟩

def entity_declaration_parent : ModelRelationFact :=
  ⟨model_declaration_parent.source ++ "//Entity Declaration", is_narrower_than, model_declaration_parent.source⟩


def property_declaration_template_parent : ModelRelationFact :=
  ⟨entity_declaration_parent.source ++ "//Property Declaration", is_narrower_than, entity_declaration_parent.source⟩

end Anechoic.Model
```
