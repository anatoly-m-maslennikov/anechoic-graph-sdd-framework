## Summary

Component Relation Property Pattern

## Meaning

Component Relations admits references to formal Spec sections and owned Endpoints.

## Formal Manifest

```lean
def component_relation_pattern : PropertyPattern where
  owner := Component.relations.ref
  names := [has_formal_spec.name, has_endpoints.name]
```
