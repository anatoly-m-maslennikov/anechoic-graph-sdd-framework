---
Atom Family: SPEC
Atom ID: AN-S-5521
Concern:
  Subject: ID
  Path: Graph/Node//Artifact//SSOT//Recorded//Event Record
  Relation: IS_PROPERTY_OF
Context:
  Template: property_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5521@4
  - AN-S-5521@1
  - AN-S-5521@2
  - AN-S-5521@3
State:
  Status: archived
  Version: 5
---

## Summary

Graph/Node//Artifact//SSOT//Recorded//Event Record.ID Manifest

## Meaning

ID identifies the Event Record.

## Formal Manifest

```lean
import LAYER_1_LEAN_EDSL_C224.model_manifest_anechoic_lean_edsl_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_manifest_event_record_model_manifest
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_manifest_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def id : PropertyManifest where
  property := ⟨"ID"⟩
  subject := .owned (.node event_record.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1, authority := some "SSOT" }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»

end Anechoic.Model
```
