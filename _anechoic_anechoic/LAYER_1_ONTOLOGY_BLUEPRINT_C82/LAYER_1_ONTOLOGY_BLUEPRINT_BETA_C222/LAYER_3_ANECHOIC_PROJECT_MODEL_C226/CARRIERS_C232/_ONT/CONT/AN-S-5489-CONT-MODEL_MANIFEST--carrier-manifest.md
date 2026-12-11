---
Atom Family: SPEC
Atom ID: AN-S-5489
Concern:
  Subject: Carrier
  Path: Model
  Relation: IS_CONTAINED_BY
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C232
  IS_REPLACEMENT_FOR:
  - AN-S-5489@4
  - AN-S-5489@1
  - AN-S-5489@2
  - AN-S-5489@3
State:
  Status: active
  Version: 5
---

## Summary

Carrier Manifest

## Meaning

A Carrier holds or represents an entity.
The representation and the entity each have their own identity.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_anechoic_canonical_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_model_template_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_contained_by
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def carrier_parent : ModelRelationFact :=
  ⟨"Carrier", is_contained_by, anechoic_model.address⟩

end Anechoic.Model
```
