---
Atom Family: SPEC
Atom ID: AN-S-5724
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

Template Scope Manifest

## Meaning

A Template declares the kind of artifact it governs.
The four scopes are Model, Project, Ticket, and Project Config.

## Formal Manifest

```lean
inductive TemplateScope where
  | model | project | ticket | project_config
  deriving DecidableEq, Repr
```
