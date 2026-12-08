# Template Scope Manifest

## Meaning

A Template declares the kind of artifact it governs.
The four scopes are Model, Project, Ticket, and Project Config.

## Formal Manifest

```lean
inductive TemplateScope where
  | model | project | ticket | project_config
  deriving DecidableEq, Repr
```

## Formal Validation

```lean
example : ([TemplateScope.model, .project, .ticket, .project_config] : List TemplateScope).Nodup := by decide
```
