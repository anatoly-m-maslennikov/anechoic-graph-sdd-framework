---
Atom Family: SPEC
Atom ID: AN-S-5716
Concern:
  Subject: Project Declaration
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Structure
    Declaration//Component Declaration
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5716@4
  - AN-S-5716@1
  - AN-S-5716@2
  - AN-S-5716@3
State:
  Status: active
  Version: 5
---

## Summary

Project Declaration Template

## Meaning

A Project Declaration is a Component Declaration for the Project root.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_component_declaration_template_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def project_declaration_template : AtomTemplate where
  name := "Project Declaration"
  scope := .project
  parent := component_declaration_template.ref
  token := "project_declaration"
  sections := component_declaration_template.sections

def project_declaration_template_parent : ModelRelationFact :=
  ⟨project_declaration_template.ref.name, is_narrower_than, project_declaration_template.parent.name⟩

end Anechoic.Model
```
