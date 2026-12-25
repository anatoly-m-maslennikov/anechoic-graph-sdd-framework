---
Atom Family: SPEC
Atom ID: AN-S-5521
Concern:
  Subject: ID
  Path: Graph/Node//Artifact//SSOT//Recorded//Event Record
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5521@6
  - AN-S-5521@5
  - AN-S-5521@4
  - AN-S-5521@1
  - AN-S-5521@2
  - AN-S-5521@3
State:
  Status: active
  Version: 7
---

## Summary

Graph/Node//Artifact//SSOT//Recorded//Event Record.ID Declaration

## Meaning

ID identifies the Event Record.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_declaration_event_record_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def id : PropertyDeclaration where
  property := ⟨"ID"⟩
  authority := "SSOT"
  subject := .owned (.node event_record.ref)
  cardinality := exactly 1
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»

end Anechoic.Model
```
