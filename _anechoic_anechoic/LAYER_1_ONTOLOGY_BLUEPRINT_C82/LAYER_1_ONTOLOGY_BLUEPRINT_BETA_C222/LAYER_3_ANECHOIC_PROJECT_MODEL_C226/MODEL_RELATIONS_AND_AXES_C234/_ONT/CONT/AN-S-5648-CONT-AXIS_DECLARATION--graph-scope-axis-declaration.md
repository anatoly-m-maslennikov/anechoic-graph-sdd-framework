---
Atom Family: SPEC
Atom ID: AN-S-5648
Concern:
  Subject: Graph Scope
  Path: Graph/Axis
  Relation: IS_INSTANTIATION_OF
Context:
  Template: axis_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5648@5
  - AN-S-5648@4
  - AN-S-5648@1
  - AN-S-5648@2
  - AN-S-5648@3
State:
  Status: active
  Version: 6
---

## Summary

Graph Scope Axis Declaration

## Meaning

Graph Scope distinguishes Model declarations from Structure instances.
A Relation endpoint may admit either scope or both.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_general_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def graph_scope : AxisDeclaration where
  name := "Graph Scope"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list ["Model", "Structure"])

def graph_scope_parent : ModelRelationFact :=
  axis_model_parent graph_scope axis.parent_fact.source

end Anechoic.Model
```
