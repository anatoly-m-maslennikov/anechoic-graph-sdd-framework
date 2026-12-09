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
