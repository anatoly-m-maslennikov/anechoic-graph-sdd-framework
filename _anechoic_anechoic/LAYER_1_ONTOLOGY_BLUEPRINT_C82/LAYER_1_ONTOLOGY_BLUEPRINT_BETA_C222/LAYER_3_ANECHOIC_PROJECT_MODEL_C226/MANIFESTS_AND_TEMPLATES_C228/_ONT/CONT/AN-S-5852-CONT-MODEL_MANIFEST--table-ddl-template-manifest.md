---
Atom Family: SPEC
Atom ID: AN-S-5852
Concern:
  Subject: Table DDL
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure Manifest//Declared Package Manifest//Schema Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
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

Table DDL Template Manifest

## Meaning

Table DDL declares how to create, alter, or drop a table. Its Formal DDL
section contains one SQL block and permits multiline statements.

For a fixed table, the SQL declares the schema directly. For a Model-derived
table, a formal Solution generates the SQL from the applicable Model and
validates it before execution. Both forms use the same Table DDL Template.

The Formal Identity names the owner and the qualified object in Lean.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_schema_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
namespace Anechoic.Model
open Anechoic.RelationModel

def table_ddl_template : AtomTemplate where
  name := "Table DDL"
  scope := .project
  parent := schema_manifest_template.ref
  token := "table_ddl"
  formal_language := .sql

def table_ddl_template_parent : ModelRelationFact :=
  ⟨table_ddl_template.ref.name, is_narrower_than, table_ddl_template.parent.name⟩

end Anechoic.Model
```
