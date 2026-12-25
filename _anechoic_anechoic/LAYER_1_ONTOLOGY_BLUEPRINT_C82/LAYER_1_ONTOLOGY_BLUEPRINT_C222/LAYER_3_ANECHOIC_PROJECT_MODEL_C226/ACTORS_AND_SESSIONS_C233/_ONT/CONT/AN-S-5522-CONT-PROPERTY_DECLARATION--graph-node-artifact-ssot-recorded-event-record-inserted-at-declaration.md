---
Atom Family: SPEC
Atom ID: AN-S-5522
Concern:
  Subject: Inserted At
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
  - AN-S-5522@7
  - AN-S-5522@6
  - AN-S-5522@5
  - AN-S-5522@4
  - AN-S-5522@1
  - AN-S-5522@2
  - AN-S-5522@3
State:
  Status: active
  Version: 8
---

## Summary

Graph/Node//Artifact//SSOT//Recorded//Event Record.Inserted At Declaration

## Meaning

Inserted At records when the database accepted the row.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_declaration_event_record_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Artifact//SSOT//Recorded//Event Record»

def inserted_at : PropertyDeclaration where
  property := ⟨"Inserted At"⟩
  authority := "SSOT"
  subject := .owned (.node event_record.ref)
  after := some ⟨some event_record.ref, ["Happened At"]⟩
  cardinality := exactly 1
  value := {
    format := String
    cardinality := exactly 1
    rule := some zoned_iso8601
  }

end «Graph/Node//Artifact//SSOT//Recorded//Event Record»

end Anechoic.Model
```
