---
Atom Family: SPEC
Atom ID: AN-S-5852
Concern:
  Subject: Table DDL
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Structure Declaration//Declared Package//Declared Schema
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5852@1
State:
  Status: active
  Version: 2
---

## Summary

Table DDL Template Declaration

## Meaning

Table DDL declares how to create, alter, or drop a table. Its Formal DDL
section contains one SQL block and permits multiline statements.

For a fixed table, the SQL declares the schema directly. For a Model-derived
table, a formal Solution generates the SQL from the applicable Model and
validates it before execution. Both forms use the same Table DDL Template.

The Formal Identity names the owner and the qualified object in Lean.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_declared_schema_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
namespace Anechoic.Model
open Anechoic.RelationModel

def table_ddl_template : AtomTemplate where
  name := "Table DDL"
  scope := .project
  parent := declared_schema_template.ref
  token := "table_ddl"
  sections := declared_schema_template.sections.map (fun heading => if heading == "Formal Schema" then "Formal DDL" else heading)
  formal_language := .sql

def table_ddl_template_parent : ModelRelationFact :=
  ⟨table_ddl_template.ref.name, is_narrower_than, table_ddl_template.parent.name⟩

end Anechoic.Model
```
