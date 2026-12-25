---
Atom Family: SPEC
Atom ID: AN-S-5493
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5493@1
  - AN-S-5493@2
State:
  Status: archived
  Version: 3
---

## Summary

Component Endpoint References

## Meaning

has_endpoints selects Endpoint IDs from Endpoints with the Component as direct Parent.

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5492
def derive_component_endpoint_ids (component_id : String)
    (entries : List (ComponentIdentity × Option String)) : List String :=
  entries.filterMap fun (identity, parent) =>
    if identity.kind == .api_endpoint && parent == some component_id then some identity.id
    else none
```
