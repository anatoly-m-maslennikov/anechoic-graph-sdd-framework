## Summary

has_endpoints

## Meaning

Relate a Component to the API Endpoints it directly owns.
The Endpoint Parent supplies the ownership.

## Formal Manifest

```lean
def has_endpoints : Relation where
  name := "has_endpoints"
  endpoints := [
    { source := { level := .instances, allowed_types := ["Component"] }
      target := { level := .instances, allowed_types := ["API Endpoint"] } }
  ]
  definition := .from_evidence "Component Endpoint References"

def has_endpoints_parent : ModelRelationFact :=
  relation_instance_parent has_endpoints
```
