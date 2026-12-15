---
Atom Family: SPEC
Atom ID: AN-S-5723
Concern:
  Subject: Target Domain
  Path: Graph/Axis
  Relation: IS_INSTANTIATION_OF
Context:
  Template: axis_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C234
  IS_REPLACEMENT_FOR:
  - AN-S-5723@4
  - AN-S-5723@1
  - AN-S-5723@2
  - AN-S-5723@3
State:
  Status: archived
  Version: 5
---

## Summary

Target Domain Axis Manifest

## Meaning

The target of an allowed Relation pair takes one domain from its declared alternatives.
The other endpoint has its own domain in the same pair.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_general_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def target_domain_axis : AxisManifest where
  name := "Target Domain"
  axes := { obligatoriness := "Mandatory", authority := "SSOT" }
  rule := some (.closed_list endpoint_domain_values)
  applies_to := some [EndpointSide.target.axis_subject]

def target_domain_parent : ModelRelationFact :=
  axis_model_parent target_domain_axis axis.parent_fact.source

end Anechoic.Model
```
