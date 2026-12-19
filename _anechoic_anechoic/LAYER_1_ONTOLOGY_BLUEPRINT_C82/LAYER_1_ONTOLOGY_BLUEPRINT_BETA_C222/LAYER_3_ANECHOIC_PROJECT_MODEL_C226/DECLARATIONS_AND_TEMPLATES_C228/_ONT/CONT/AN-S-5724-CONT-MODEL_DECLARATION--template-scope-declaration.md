---
Atom Family: SPEC
Atom ID: AN-S-5724
Context:
  Template: model_declaration
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C228
  IS_REPLACEMENT_FOR:
  - AN-S-5724@2
  - AN-S-5724@1
State:
  Status: active
  Version: 3
---

## Summary

Template Scope Declaration

## Meaning

A Template declares the kind of artifact it governs.
The four scopes are Model, Project, Ticket, and Project Config.

## Formal Declaration

```lean
namespace Anechoic.Model

inductive TemplateScope where
  | model | project | ticket | project_config
  deriving DecidableEq, Repr

end Anechoic.Model
```
