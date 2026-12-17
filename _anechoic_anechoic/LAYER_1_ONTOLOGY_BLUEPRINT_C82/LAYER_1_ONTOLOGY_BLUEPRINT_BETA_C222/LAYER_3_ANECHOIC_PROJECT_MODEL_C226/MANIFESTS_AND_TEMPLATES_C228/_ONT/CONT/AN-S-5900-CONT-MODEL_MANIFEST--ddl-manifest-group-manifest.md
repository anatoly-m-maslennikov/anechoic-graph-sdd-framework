---
Atom Family: SPEC
Atom ID: AN-S-5900
Concern:
  Subject: DDL Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Structure Manifest//Endpoint Manifest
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

DDL Manifest Group Manifest

## Meaning

DDL Manifest groups Endpoint Templates that declare database objects.
Table DDL, View DDL, and Materialized View DDL are its concrete Templates.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ATOMS_C229.model_manifest_atom_template_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_endpoint_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def ddl_manifest_parent : ModelRelationFact :=
  ⟨endpoint_manifest_template.ref.name ++ "//DDL Manifest", is_narrower_than,
    endpoint_manifest_template.ref.name⟩

end Anechoic.Model
```
