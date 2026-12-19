---
Atom Family: SPEC
Atom ID: AN-S-5901
Concern:
  Subject: Materialized View DDL
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Structure Declaration//Declared Package//Declared Schema
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
State:
  Status: active
  Version: 1
---

## Summary

Materialized View DDL Template Declaration

## Meaning

Materialized View DDL declares the definition of a materialized view.
Its Purpose describes the materialized result. Formal DDL contains one
SQL block and permits multiline statements.

The Formal Identity names the owner and the qualified object in Lean.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_declared_schema_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_table_ddl_template_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

def materialized_view_ddl_template : AtomTemplate where
  name := "Materialized View DDL"
  scope := .project
  parent := declared_schema_template.ref
  token := "materialized_view_ddl"
  sections := table_ddl_template.sections
  formal_language := .sql

def materialized_view_ddl_template_parent : ModelRelationFact :=
  ⟨materialized_view_ddl_template.ref.name, is_narrower_than, materialized_view_ddl_template.parent.name⟩

end Anechoic.Model
```
