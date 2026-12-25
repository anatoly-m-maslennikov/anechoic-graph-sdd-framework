---
Atom Family: SPEC
Atom ID: AN-S-5718
Concern:
  Subject: Solution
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
  - AN-S-5718@5
  - AN-S-5718@4
  - AN-S-5718@1
  - AN-S-5718@2
  - AN-S-5718@3
State:
  Status: active
  Version: 6
---

## Summary

Solution Template Declaration

## Meaning

A Solution describes how its owner satisfies its Endpoint Contracts.
A Component Solution may implement several Endpoints. An Endpoint
Package has one Endpoint Solution. A separate Solution Spec Atom may
cite the Endpoints it covers.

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

def solution_template : AtomTemplate where
  name := "Solution"
  scope := .project
  parent := spec_atom_family.node_ref
  token := "solution"

def solution_template_parent : ModelRelationFact :=
  ⟨solution_template.ref.name, is_narrower_than, solution_template.parent.name⟩

end Anechoic.Model
```
