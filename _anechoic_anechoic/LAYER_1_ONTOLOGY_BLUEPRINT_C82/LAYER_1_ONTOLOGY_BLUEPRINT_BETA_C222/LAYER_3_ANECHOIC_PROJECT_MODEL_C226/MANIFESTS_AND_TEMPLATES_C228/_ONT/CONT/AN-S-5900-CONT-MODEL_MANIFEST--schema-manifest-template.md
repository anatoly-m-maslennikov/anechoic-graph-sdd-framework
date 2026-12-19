---
Atom Family: SPEC
Atom ID: AN-S-5900
Concern:
  Subject: Schema Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure Manifest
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

Schema Manifest Template

## Meaning

A Schema declares data shape. It belongs to a Component or one of its
Declared Packages. The Formal Identity is Lean and names the owner and
the Schema. Use a JSON block for JSON Schema. Table DDL, View DDL, and
Materialized View DDL specialize the Schema definition in SQL.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_specification_manifest_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
namespace Anechoic.Model
open Anechoic.RelationModel

def schema_manifest_template : AtomTemplate where
  name := "Schema Manifest"
  scope := .project
  parent := ⟨structure_manifest_parent.source⟩
  token := "schema_manifest"
  formal_language := .json

def schema_manifest_template_parent : ModelRelationFact :=
  ⟨schema_manifest_template.ref.name, is_narrower_than, schema_manifest_template.parent.name⟩

structure SchemaIdentity where
  owner : String
  name : String
  deriving DecidableEq, Repr

end Anechoic.Model
```
