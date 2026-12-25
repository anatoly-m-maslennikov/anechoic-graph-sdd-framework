---
Atom Family: SPEC
Atom ID: AN-S-5711
Concern:
  Subject: Declared Package
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Structure
    Declaration
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5711@7
  - AN-S-5711@6
  - AN-S-5711@5
  - AN-S-5711@4
  - AN-S-5711@1
  - AN-S-5711@2
  - AN-S-5711@3
State:
  Status: active
  Version: 8
---

## Summary

Declared Package Template

## Meaning

A Declared Package names a package contained by a Component. A callable package
declares one Endpoint. A Component can declare multiple Endpoints directly.
Formal Identity identifies the owner. Formal Access defines `access` once.
Formal Contract defines the Endpoint Contract for each declared Endpoint.
Formal Solution defines the behavior. Each Declared Schema has its own package.

Use Lean for the package's formal sections. A callable import has an
Endpoint Contract. A dependency import alone does not declare an Endpoint.
Embedded SQL in Lean uses single-line InlineSql. Schema carriers hold
multiline DDL or JSON Schema.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_declaration_node_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_specification_declaration_group_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_component_declaration_template_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

def declared_package_template : AtomTemplate where
  name := "Declared Package"
  scope := .project
  parent := ⟨structure_declaration_parent.source⟩
  token := "declared_package"
  sections := component_declaration_template.sections ++ ["Formal Solution"]
  formal_language := .lean

def declared_package_template_parent : ModelRelationFact :=
  ⟨declared_package_template.ref.name, is_narrower_than, declared_package_template.parent.name⟩

structure InlineSql where
  text : String
  single_line : text.toList.contains '\n' = false ∧ text.toList.contains '\r' = false

end Anechoic.Model
```
