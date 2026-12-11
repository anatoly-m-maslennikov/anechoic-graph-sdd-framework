---
Atom Family: SPEC
Atom ID: AN-S-5432
Concern:
  Subject: API Endpoint
  Path: Component
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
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

An API Endpoint is a narrower type of Component. It is a named operation owned by a Component.
The Endpoint Manifest declares its ID, parameters, output, Contract, and Solution.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.node_manifest_component_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def api_endpoint_parent : ModelRelationFact :=
  ⟨"API Endpoint", is_narrower_than, component.ref.name⟩

end Anechoic.Model
```
