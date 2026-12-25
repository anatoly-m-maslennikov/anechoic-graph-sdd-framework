---
Atom Family: SPEC
Atom ID: AN-S-5743
Context:
  Template: constraint_manifest
  Specification:
    Tier: 2
    Viewpoint: ONT/CONT
Relations:
  IS_CONTAINED_BY: C229
  IS_REPLACEMENT_FOR:
  - AN-S-5743@1
State:
  Status: archived
  Version: 2
---

## Summary

Ticket Target Constraint Manifest

## Formal Manifest

```lean
def ticket_target_admitted (present component_present endpoint_present : Bool) : Bool :=
  !present || component_present || endpoint_present

def ticket_target_constraint : InstanceConstraint (Bool × Bool × Bool) where
  name := "Target requires a Component ID or Endpoint ID"
  properties := [Atom.Header.Context.Ticket.target, Atom.Header.Context.Ticket.Target.component,
    Atom.Header.Context.Ticket.Target.endpoint]
  holds := fun (present, component_present, endpoint_present) =>
    ticket_target_admitted present component_present endpoint_present = true
```
