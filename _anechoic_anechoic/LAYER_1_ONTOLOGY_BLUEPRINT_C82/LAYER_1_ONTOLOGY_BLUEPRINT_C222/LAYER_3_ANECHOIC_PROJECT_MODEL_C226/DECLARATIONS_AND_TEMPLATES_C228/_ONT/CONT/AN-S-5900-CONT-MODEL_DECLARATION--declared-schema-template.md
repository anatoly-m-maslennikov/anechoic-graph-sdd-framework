---
Atom Family: SPEC
Atom ID: AN-S-5900
Concern:
  Subject: Declared Schema
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Declaration//Structure Declaration//Declared Package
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

Declared Schema Template

## Meaning

A Schema declares data shape and has its own Declared Package.
The Formal Identity is Lean and names the owner and the Schema. Use a JSON block for JSON Schema. Table DDL, View DDL, and
Materialized View DDL specialize the Schema definition in SQL.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_declaration_atom_template_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_declared_package_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_template_scope_declaration
namespace Anechoic.Model
open Anechoic.RelationModel

def declared_schema_template : AtomTemplate where
  name := "Declared Schema"
  scope := .project
  parent := declared_package_template.ref
  token := "declared_schema"
  sections := ["Purpose", "Formal Identity", "Formal Schema"]
  formal_language := .json

def declared_schema_template_parent : ModelRelationFact :=
  ⟨declared_schema_template.ref.name, is_narrower_than, declared_schema_template.parent.name⟩

structure SchemaIdentity where
  owner : String
  name : String
  deriving DecidableEq, Repr

end Anechoic.Model
```
