---
Atom Family: SPEC
Atom ID: AN-S-5665
Concern:
  Subject: Obligatoriness
  Path: Graph/Axis//Meta Axis
  Relation: IS_INSTANTIATION_OF
Context:
  Template: axis_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5665@3
  - AN-S-5665@1
  - AN-S-5665@2
State:
  Status: archived
  Version: 4
---

## Summary

Obligatoriness Axis Manifest

## Meaning

Obligatoriness classifies an Axis as Mandatory or Optional.
It is an instance of Meta Axis and is itself Mandatory.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_general_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_meta_axis_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def axis_obligatoriness_values : List String := ["Mandatory", "Optional"]

end Anechoic.Model

namespace Anechoic.Model
open Anechoic.RelationModel

def axis_obligatoriness : AxisManifest where
  name := "Obligatoriness"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list axis_obligatoriness_values)
  applies_to := some [axis.parent_fact.source]

def axis_obligatoriness_parent : ModelRelationFact :=
  axis_model_parent axis_obligatoriness meta_axis.parent_fact.source

end Anechoic.Model
```
