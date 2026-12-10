---
Atom Family: SPEC
Atom ID: AN-S-5660
Context:
  Template: model_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C226
State:
  Status: archived
  Version: 1
---

## Summary

Model Template Manifest

## Meaning

A Model declares a name and a stable Model address.
Its branches refer to that address.

## Formal Manifest

```lean
structure Model where
  name : String
  address : String
```
