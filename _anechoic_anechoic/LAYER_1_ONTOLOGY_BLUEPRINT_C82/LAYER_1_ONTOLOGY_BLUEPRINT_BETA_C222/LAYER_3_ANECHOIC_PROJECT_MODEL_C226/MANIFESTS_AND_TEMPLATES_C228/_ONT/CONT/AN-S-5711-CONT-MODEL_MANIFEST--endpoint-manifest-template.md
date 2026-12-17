---
Atom Family: SPEC
Atom ID: AN-S-5711
Concern:
  Subject: Endpoint Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure
    Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5711@7
  - AN-S-5711@6
  - AN-S-5711@5
  - AN-S-5711@4
  - AN-S-5711@1
  - AN-S-5711@2
  - AN-S-5711@3
State:
  Status: active
  Version: 8
---

## Summary

Endpoint Manifest Template

## Meaning

An Endpoint Manifest declares the interface and implementation of one Endpoint.
Its Spec Atom belongs to the owning Component.

Declare a prose Purpose, formal Identity, formal Contract, and Solution.
The Solution is one Lean block. Declare imports before supporting Endpoints
and the implementation in that block. Express SQL embedded in Lean as a
single-line InlineSql value.

Import Manifest and DDL Manifest specialize this Template.
Each subtype declares its own formal sections and language.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_node_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_specification_manifest_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_template_scope_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def endpoint_manifest_template : AtomTemplate where
  name := "Endpoint Manifest"
  scope := .project
  parent := ⟨structure_manifest_parent.source⟩
  token := "endpoint_manifest"
  formal_language := .lean

def endpoint_manifest_template_parent : ModelRelationFact :=
  ⟨endpoint_manifest_template.ref.name, is_narrower_than, endpoint_manifest_template.parent.name⟩

structure InlineSql where
  text : String
  single_line : text.toList.contains '\n' = false ∧ text.toList.contains '\r' = false

end Anechoic.Model
```
