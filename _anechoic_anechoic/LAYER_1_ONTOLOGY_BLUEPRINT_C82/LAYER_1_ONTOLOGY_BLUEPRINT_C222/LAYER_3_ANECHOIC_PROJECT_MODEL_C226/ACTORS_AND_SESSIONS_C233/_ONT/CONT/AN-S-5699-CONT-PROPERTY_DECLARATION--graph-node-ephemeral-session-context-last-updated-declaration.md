---
Atom Family: SPEC
Atom ID: AN-S-5699
Concern:
  Subject: Last Updated
  Path: Graph/Node//Ephemeral//Session Context
  Relation: IS_PROPERTY_OF
Context:
  Template: property_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5699@7
  - AN-S-5699@6
  - AN-S-5699@5
  - AN-S-5699@4
  - AN-S-5699@1
  - AN-S-5699@2
  - AN-S-5699@3
State:
  Status: active
  Version: 8
---

## Summary

Graph/Node//Ephemeral//Session Context.Last Updated Declaration

## Meaning

Last Updated records when the context last changed.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_declaration_session_context_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Ephemeral//Session Context»

def last_updated : PropertyDeclaration where
  property := ⟨"Last Updated"⟩
  authority := "SSOT"
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["Created At"]⟩
  value := {
    format := String
    cardinality := exactly 1
    rule := some zoned_iso8601
  }

end «Graph/Node//Ephemeral//Session Context»

end Anechoic.Model
```
