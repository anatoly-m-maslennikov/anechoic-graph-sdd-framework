---
Atom Family: SPEC
Atom ID: AN-S-5697
Concern:
  Subject: Created At
  Path: Graph/Node//Ephemeral//Session Context
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5697@5
  - AN-S-5697@4
  - AN-S-5697@1
  - AN-S-5697@2
  - AN-S-5697@3
State:
  Status: archived
  Version: 6
---

## Summary

Graph/Node//Ephemeral//Session Context.Created At Manifest

## Meaning

Created At records when the session began.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_manifest_session_context_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Ephemeral//Session Context»

def created_at : PropertyManifest where
  property := ⟨"Created At"⟩
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Harness"]⟩
  value := {
    format := String
    cardinality := exactly 1
    authority := some "SSOT"
    rule := some zoned_iso8601
  }

end «Graph/Node//Ephemeral//Session Context»

end Anechoic.Model
```
