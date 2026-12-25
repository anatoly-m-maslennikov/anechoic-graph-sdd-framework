---
Atom Family: SPEC
Atom ID: AN-S-5698
Concern:
  Subject: Harness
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
  - AN-S-5698@6
  - AN-S-5698@5
  - AN-S-5698@4
  - AN-S-5698@1
  - AN-S-5698@2
  - AN-S-5698@3
State:
  Status: active
  Version: 7
---

## Summary

Graph/Node//Ephemeral//Session Context.Harness Declaration

## Meaning

Harness names the tool that hosts the session.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_declaration_session_context_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_property_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

namespace «Graph/Node//Ephemeral//Session Context»

def harness : PropertyDeclaration where
  property := ⟨"Harness"⟩
  authority := "SSOT"
  subject := .owned (.node session_context.ref)
  after := some ⟨some session_context.ref, ["LLM Provider"]⟩
  value := { format := String, cardinality := exactly 1 }

end «Graph/Node//Ephemeral//Session Context»

end Anechoic.Model
```
