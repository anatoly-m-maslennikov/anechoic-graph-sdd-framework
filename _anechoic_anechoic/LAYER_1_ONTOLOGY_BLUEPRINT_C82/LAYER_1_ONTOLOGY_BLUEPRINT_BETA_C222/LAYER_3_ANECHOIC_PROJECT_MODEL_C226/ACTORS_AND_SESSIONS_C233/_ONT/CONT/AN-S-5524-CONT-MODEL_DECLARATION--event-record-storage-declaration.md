---
Atom Family: SPEC
Atom ID: AN-S-5524
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C233
  IS_REPLACEMENT_FOR:
  - AN-S-5524@4
  - AN-S-5524@1
  - AN-S-5524@2
  - AN-S-5524@3
State:
  Status: active
  Version: 5
---

## Summary

Event Record Storage Declaration

## Meaning

An Event Record is a Database Record in `events_records`.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.CARRIERS_C232.model_declaration_database_record_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.ACTORS_AND_SESSIONS_C233.node_declaration_event_record_model_declaration
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.DECLARATIONS_AND_TEMPLATES_C228.model_declaration_pattern_declaration_template
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_AND_GRAPH_C227.model_declaration_node_declarations
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.MODEL_RELATIONS_AND_AXES_C234.model_declaration_relation_declarations
namespace Anechoic.Model
open Anechoic.RelationModel

def event_record_storage : PatternDeclaration (NodeRef × String × String) where
  name := "Event Record storage"
  rules := [(event_record.ref, database_record_parent.source, "events_records")]

end Anechoic.Model
```
