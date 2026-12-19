---
Atom Family: SPEC
Atom ID: AN-S-5901
Concern:
  Subject: Materialized View DDL
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure Manifest//Declared Package Manifest//Schema Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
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

Materialized View DDL Template Manifest

## Meaning

Materialized View DDL declares the definition of a materialized view.
Its Purpose describes the materialized result. Formal DDL contains one
SQL block and permits multiline statements.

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

def materialized_view_ddl_template : AtomTemplate where
  name := "Materialized View DDL"
  scope := .project
  parent := schema_manifest_template.ref
  token := "materialized_view_ddl"
  formal_language := .sql

def materialized_view_ddl_template_parent : ModelRelationFact :=
  ⟨materialized_view_ddl_template.ref.name, is_narrower_than, materialized_view_ddl_template.parent.name⟩

end Anechoic.Model
```
