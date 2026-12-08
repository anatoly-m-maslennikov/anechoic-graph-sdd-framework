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
