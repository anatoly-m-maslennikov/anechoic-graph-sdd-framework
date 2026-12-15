---
Atom Family: SPEC
Atom ID: AN-S-5761
Concern:
  Subject: CARRIES_SSOT_FOR
  Path: Graph/Relation
  Relation: IS_INSTANTIATION_OF
Context:
  Template: relation_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5761@5
  - AN-S-5761@4
  - AN-S-5761@1
  - AN-S-5761@2
  - AN-S-5761@3
State:
  Status: archived
  Version: 6
---

## Summary

CARRIES_SSOT_FOR

## Meaning

Relate a Carrier to the Artifact it represents authoritatively.
An Atom binding identifies the exact revision.

## Formal Manifest

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.REALIZATION_C231.model_manifest_package_model_address_manifest
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.relation_manifest_is_instantiation_of
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
namespace Anechoic.RelationModel
open Anechoic.Model

def carries_ssot_for : Relation where
  name := "CARRIES_SSOT_FOR"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Carrier"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom"], reference_form := some "exact_atom_revision" } },
    { source := { level := .instances, allowed_types := ["Carrier"] }
      target := { level := .instances, allowed_types := ["Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module//Asset", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Atom Family", "Graph/Node//Artifact//SSOT//Prescribed/Structure/Component", "Graph/Node//Artifact//SSOT//Recorded//Event Record", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module", package_model_address, "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Prompt", "Graph/Node//Artifact//SSOT//Realization/Content Artifacts/Module/Unit"] } }
  ]
  definition := .ssot
  endpoint_constraints := [
    { side := .target, other_count := some ⟨1, some 1⟩ }
  ]

def carries_ssot_for_parent : ModelRelationFact :=
  relation_model_parent carries_ssot_for

end Anechoic.RelationModel
```
