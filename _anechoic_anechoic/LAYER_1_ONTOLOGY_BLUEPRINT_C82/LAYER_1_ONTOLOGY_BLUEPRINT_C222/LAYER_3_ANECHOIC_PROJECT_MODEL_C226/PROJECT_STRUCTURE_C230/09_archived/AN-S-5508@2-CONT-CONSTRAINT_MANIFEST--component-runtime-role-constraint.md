---
Atom Family: SPEC
Atom ID: AN-S-5508
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C230
  IS_REPLACEMENT_FOR:
  - AN-S-5508@1
State:
  Status: archived
  Version: 2
---

## Summary

Component Runtime Role Constraint

## Formal Manifest

```lean
def component_runtime_role_constraint : InstanceConstraint (String × Option String) where
  name := "Root Runtime runs in its own process"
  properties := [Component.Parameters.execution, Component.Parameters.runtime_role]
  holds := fun (execution, role) => role.isSome → execution = "Process"
```

### Meaning

Only a Component that runs in a Process can carry the Root Runtime role.
