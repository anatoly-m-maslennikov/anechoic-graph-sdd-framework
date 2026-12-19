---
Atom Family: SPEC
Atom ID: AN-S-5711
Concern:
  Subject: Declared Package Manifest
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

Declared Package Manifest Template

## Meaning

A Declared Package Manifest names a package contained by a Component and
declares its Identity, Contract with Access, and Solution. It may declare zero or more
Endpoints and Schemas. A Component may declare the same kinds directly.
An Endpoint has a protocol binding, input, and output. A Schema has a
definition in SQL DDL or JSON Schema.

Use Lean for the package's formal sections. A callable import has an
Endpoint Contract. A dependency import alone does not declare an Endpoint.
Embedded SQL in Lean uses single-line InlineSql. Schema carriers hold
multiline DDL or JSON Schema.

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

def declared_package_manifest_template : AtomTemplate where
  name := "Declared Package Manifest"
  scope := .project
  parent := ⟨structure_manifest_parent.source⟩
  token := "declared_package_manifest"
  formal_language := .lean

def declared_package_manifest_template_parent : ModelRelationFact :=
  ⟨declared_package_manifest_template.ref.name, is_narrower_than, declared_package_manifest_template.parent.name⟩

structure InlineSql where
  text : String
  single_line : text.toList.contains '\n' = false ∧ text.toList.contains '\r' = false

end Anechoic.Model
```
