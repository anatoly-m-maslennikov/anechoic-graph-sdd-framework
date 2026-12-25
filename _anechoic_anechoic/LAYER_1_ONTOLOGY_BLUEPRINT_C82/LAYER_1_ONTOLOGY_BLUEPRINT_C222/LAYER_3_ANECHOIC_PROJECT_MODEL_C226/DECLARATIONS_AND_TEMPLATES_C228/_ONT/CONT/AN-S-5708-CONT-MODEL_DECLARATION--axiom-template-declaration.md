---
Atom Family: SPEC
Atom ID: AN-S-5708
Concern:
  Subject: Axiom
  Path: ProjectModel
  Relation: IS_CONTAINED_BY
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5708@5
  - AN-S-5708@4
  - AN-S-5708@1
  - AN-S-5708@2
  - AN-S-5708@3
State:
  Status: active
  Version: 6
---

## Summary

Axiom Template Declaration

## Meaning

An Axiom records a fundamental Project rule.
The Anechoic Model declares this Template.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_anechoic_canonical_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_anechoic_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_project_model_type_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_specification_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def axiom_template : AtomTemplate where
  name := "Axiom"
  scope := .project
  parent := spec_atom_family.node_ref
  token := "axiom"
  allows_omission := true

def axiom_template_parent : ModelRelationFact :=
  ⟨axiom_template.ref.name, is_narrower_than, axiom_template.parent.name⟩

def axiom_template_ownership : ModelRelationFact :=
  ⟨axiom_template.ref.name, is_contained_by, anechoic_project_model.address⟩

end Anechoic.Model
```
