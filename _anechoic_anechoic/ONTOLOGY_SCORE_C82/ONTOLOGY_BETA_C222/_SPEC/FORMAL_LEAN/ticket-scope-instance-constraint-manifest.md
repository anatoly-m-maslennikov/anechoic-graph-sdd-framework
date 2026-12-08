## Summary

Ticket Scope Constraint Manifest

## Formal Manifest

```lean
def ticket_scope_admitted (family : AtomFamily) (scope : Option String) : Bool :=
  scope.isNone || family == .ticket

def ticket_scope_constraint : InstanceConstraint (AtomFamily × Option String) where
  name := "Scope belongs to Ticket Atoms"
  properties := [Atom.Header.family, Atom.Header.Context.scope]
  holds := fun (family, scope) => ticket_scope_admitted family scope = true
```

### Meaning

A Ticket Scope is optional and selects one Component or API Endpoint.
