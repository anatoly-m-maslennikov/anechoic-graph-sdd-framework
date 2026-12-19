---
Atom Family: SPEC
Atom ID: AN-S-5835
Concern:
  Subject: Method Standard
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5835@1
State:
  Status: active
  Version: 2
---

## Summary

Method Standard Template Declaration

## Meaning

A Method Standard governs how a Component and its descendants are written.
It can apply to source code and formal Spec artifacts.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_family_format
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_specification_atom_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def method_standard_template : AtomTemplate where
  name := "Method Standard"
  scope := .project
  parent := spec_atom_family.node_ref
  token := "method_standard"

def method_standard_template_parent : ModelRelationFact :=
  ⟨method_standard_template.ref.name, is_narrower_than, method_standard_template.parent.name⟩

end Anechoic.Model
```
