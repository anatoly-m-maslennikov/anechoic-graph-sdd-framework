## Summary

API Endpoint

## Meaning

An API Endpoint is a narrower type of Component. It is a named operation owned by a Component.
The Endpoint Manifest declares its ID, parameters, output, Contract, and Solution.

## Formal Manifest

```lean
def api_endpoint_parent : ModelRelationFact :=
  ⟨"API Endpoint", is_narrower_than, component.ref.name⟩
```
