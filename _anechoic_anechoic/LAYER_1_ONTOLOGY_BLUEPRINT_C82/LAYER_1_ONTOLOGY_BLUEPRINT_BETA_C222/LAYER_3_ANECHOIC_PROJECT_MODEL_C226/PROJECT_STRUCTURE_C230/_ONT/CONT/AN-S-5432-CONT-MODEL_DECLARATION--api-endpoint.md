---
Atom Family: SPEC
Atom ID: AN-S-5432
Concern:
  Subject: Endpoint
  Path: Graph/Node
  Relation: IS_NARROWER_THAN
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5432@4
  - AN-S-5432@1
  - AN-S-5432@2
  - AN-S-5432@3
State:
  Status: active
  Version: 5
---

## Summary

API Endpoint

## Meaning

An Endpoint is a callable operation with a protocol binding, input, and
output. A Component or one of its Declared Packages may declare it.
A Declared Package declares exactly one Endpoint or one Schema. A
Component may declare several Endpoints directly. Each Schema has its
own Declared Package.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.node_declaration_package_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_declaration_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def api_endpoint_parent : ModelRelationFact :=
  ⟨"Endpoint", is_narrower_than, node_parent.source⟩

def declared_package_parent : ModelRelationFact :=
  ⟨"Declared Package", is_narrower_than, package.ref.name⟩

def schema_parent : ModelRelationFact :=
  ⟨"Schema", is_narrower_than, node_parent.source⟩

structure BoundEndpoint where
  name : String
  protocol : String
  input : Type
  output : Type

inductive SchemaDeclaration where
  | ddl (name sql : String)
  | json_schema (name json : String)

inductive DeclaredPackageMember where
  | endpoint (declaration : BoundEndpoint)
  | schema (declaration : SchemaDeclaration)

structure DeclaredPackage where
  name : String
  declaration : DeclaredPackageMember

structure ComponentInterfaces where
  endpoints : List BoundEndpoint := []
  packages : List DeclaredPackage := []

end Anechoic.Model
```
