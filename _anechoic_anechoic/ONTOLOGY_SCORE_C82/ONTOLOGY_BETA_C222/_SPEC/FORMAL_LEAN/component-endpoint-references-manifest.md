## Summary

Component Endpoint References

## Meaning

HAS_ENDPOINTS selects Endpoint IDs from Endpoints with the Component as direct Parent.

## Formal Manifest

```lean
def derive_component_endpoint_ids (component_id : String)
    (entries : List (ComponentIdentity × Option String)) : List String :=
  entries.filterMap fun (identity, parent) =>
    if identity.kind == .api_endpoint && parent == some component_id then some identity.id
    else none
```
