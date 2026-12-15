---
Atom Family: SPEC
Atom ID: AN-S-5507
Concern:
  Subject: Relations
  Path: Component
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5507@4
  - AN-S-5507@1
  - AN-S-5507@2
  - AN-S-5507@3
State:
  Status: archived
  Version: 5
---

## Summary

Component Relations Property

## Meaning

Relations groups links to formal Spec sections and owned API Endpoints.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.node_manifest_component_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_manifest_has_endpoints
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.derived_relation_manifest_has_formal_spec
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_manifest_relation_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace Component

def relations : PropertyManifest where
  property := ⟨"Relations"⟩
  subject := .owned (.node component.ref)
  after := some ⟨some component.ref, ["Parameters"]⟩
  child_names := some (.closed_list [has_formal_spec.name, has_endpoints.name])
  value := { cardinality := exactly 0 }

end Component

end Anechoic.Model
```
