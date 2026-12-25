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
  - AN-S-5743@5
  - AN-S-5743@4
  - AN-S-5743@1
  - AN-S-5743@2
  - AN-S-5743@3
State:
  Status: archived
  Version: 6
---

## Summary

Ticket Target Constraint Manifest

## Formal Manifest

```lean
import Anechoic.Atoms.AN_S_5450
import Anechoic.Atoms.AN_S_5451
import Anechoic.Atoms.AN_S_5452
import Anechoic.Atoms.AN_S_5649
import Anechoic.Atoms.AN_S_5824
def ticket_target_admitted (present component_present endpoint_present : Bool) : Bool :=
  !present || component_present || endpoint_present

def ticket_target_constraint : InstanceConstraint (Bool × Bool × Bool) where
  name := "Target requires a Component ID or Endpoint ID"
  properties := [Atom.Header.Directive.Ticket.target, Atom.Header.Directive.Ticket.Target.component,
    Atom.Header.Directive.Ticket.Target.endpoint]
  holds := fun (present, component_present, endpoint_present) =>
    ticket_target_admitted present component_present endpoint_present = true
```
