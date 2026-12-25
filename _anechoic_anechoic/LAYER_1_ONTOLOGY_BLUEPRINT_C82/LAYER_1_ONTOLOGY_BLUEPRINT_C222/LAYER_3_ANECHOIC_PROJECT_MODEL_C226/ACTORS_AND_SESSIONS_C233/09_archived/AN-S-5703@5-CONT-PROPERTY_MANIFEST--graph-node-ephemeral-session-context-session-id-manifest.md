---
Atom Family: SPEC
Atom ID: AN-S-5703
Concern:
  Subject: Session ID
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
  - AN-S-5703@4
  - AN-S-5703@1
  - AN-S-5703@2
  - AN-S-5703@3
State:
  Status: archived
  Version: 5
---

## Summary

Graph/Node//Ephemeral//Session Context.Session ID Manifest

## Meaning

Session ID identifies the live session.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_manifest_session_context_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Ephemeral//Session Context»

def session_id : PropertyManifest where
  property := ⟨"Session ID"⟩
  subject := .owned (.node session_context.ref)
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Ephemeral//Session Context»

end Anechoic.Model
```
