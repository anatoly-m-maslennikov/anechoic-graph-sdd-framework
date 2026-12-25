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
State:
  Status: archived
  Version: 2
---

## Summary

Component Endpoint References

## Meaning

has_endpoints selects Endpoint IDs from Endpoints with the Component as direct Parent.

## Formal Manifest

```lean
def derive_component_endpoint_ids (component_id : String)
    (entries : List (ComponentIdentity × Option String)) : List String :=
  entries.filterMap fun (identity, parent) =>
    if identity.kind == .api_endpoint && parent == some component_id then some identity.id
    else none
```
