---
Atom Family: SPEC
Atom ID: AN-S-5518
Concern:
  Subject: Derived Relation Manifest
  Path: Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Specification//Manifest//Model
    Manifest//Entity Manifest//Relation Manifest
  Relation: IS_NARROWER_THAN
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5518@5
  - AN-S-5518@4
  - AN-S-5518@1
  - AN-S-5518@2
  - AN-S-5518@3
State:
  Status: active
  Version: 6
---

## Summary

Derived Relation Manifest

## Meaning

A Derived Relation Manifest declares a computed Relation or the reverse of an existing Relation.
The declaration supplies its endpoint pairs and derivation.

## Formal Manifest

```lean
import LAYER_2_ANECHOIC_ABSTRACT_MODEL_C225.model_manifest_relation_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_specification_manifest_group_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_narrower_than
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.Model
open Anechoic.AbstractModel Anechoic.RelationModel

def derived_relation_manifest_parent : ModelRelationFact :=
  let parent := entity_manifest_parent.source ++ "//Relation Manifest"
  ⟨parent ++ "//Derived Relation Manifest", is_narrower_than, parent⟩

def relation_manifest_template_id (relation : Anechoic.RelationModel.Relation) : String :=
  if relation.authority == "Derived" then "derived_relation_manifest"
  else "relation_manifest"

end Anechoic.Model
```
