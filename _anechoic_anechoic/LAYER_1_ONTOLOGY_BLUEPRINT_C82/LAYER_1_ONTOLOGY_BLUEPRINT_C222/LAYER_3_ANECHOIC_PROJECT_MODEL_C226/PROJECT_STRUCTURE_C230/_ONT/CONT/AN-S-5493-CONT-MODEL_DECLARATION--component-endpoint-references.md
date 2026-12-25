---
Atom Family: SPEC
Atom ID: AN-S-5493
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5493@3
  - AN-S-5493@1
  - AN-S-5493@2
State:
  Status: active
  Version: 4
---

## Summary

Component Endpoint References

## Meaning

has_endpoints selects Endpoint IDs from Endpoints with the Component as direct Parent.

## Formal Declaration

```lean
import LAYER_3_ANECHOIC_PROJECT_MODEL_C226.PROJECT_STRUCTURE_C230.model_declaration_component_formal_spec_references
namespace Anechoic.Model
open Anechoic.RelationModel

def derive_component_endpoint_ids (component_id : String)
    (entries : List (ComponentIdentity × Option String)) : List String :=
  entries.filterMap fun (identity, parent) =>
    if identity.kind == .api_endpoint && parent == some component_id then some identity.id
    else none

end Anechoic.Model
```
