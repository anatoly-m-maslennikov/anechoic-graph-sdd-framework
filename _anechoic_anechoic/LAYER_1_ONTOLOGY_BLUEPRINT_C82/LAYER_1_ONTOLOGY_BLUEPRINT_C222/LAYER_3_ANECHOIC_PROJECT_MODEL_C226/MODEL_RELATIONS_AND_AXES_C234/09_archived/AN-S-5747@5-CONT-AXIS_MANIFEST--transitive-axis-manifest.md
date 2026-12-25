---
Atom Family: SPEC
Atom ID: AN-S-5747
Concern:
  Subject: Transitive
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
  - AN-S-5747@4
  - AN-S-5747@1
  - AN-S-5747@2
  - AN-S-5747@3
State:
  Status: archived
  Version: 5
---

## Summary

Transitive Axis Manifest

## Meaning

Transitive records whether a Relation is transitive.
Its assignment is independent of other Axes.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MANIFESTS_AND_TEMPLATES_C228.model_manifest_general_manifest_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_axis_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def transitive_axis : AxisManifest where
  name := "Transitive"
  axes := { obligatoriness := "Optional", authority := "SSOT" }
  rule := some (.closed_list ["yes", "no"])
  applies_to := some ["Graph/Relation"]

def transitive_parent : ModelRelationFact :=
  axis_model_parent transitive_axis axis.parent_fact.source

end Anechoic.Model
```
