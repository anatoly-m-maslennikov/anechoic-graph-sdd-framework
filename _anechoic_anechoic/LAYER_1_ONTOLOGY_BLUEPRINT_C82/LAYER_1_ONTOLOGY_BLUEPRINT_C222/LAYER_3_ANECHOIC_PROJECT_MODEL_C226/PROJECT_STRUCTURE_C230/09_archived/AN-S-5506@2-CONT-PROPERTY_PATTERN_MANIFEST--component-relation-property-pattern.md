---
Atom Family: SPEC
Atom ID: AN-S-5506
Context:
  Template: property_pattern_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5506@1
State:
  Status: archived
  Version: 2
---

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
