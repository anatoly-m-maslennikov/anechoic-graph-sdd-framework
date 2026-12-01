---
atom_family: SPEC
atom_id: AN-S-4914
concern:
  subject: Status
  path: Model/Graph/Node//Artifact//SSOT//Prescribed/Content Artifacts/Atom//Ticket.Header.State
  relation: is_property_of
container:
  component: C9
tier: 2
context:
  template: manifest_property
  lens: DOM/CONT
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-4914@6
state:
  status: active
  version: 7
  updated_at: '2026-12-01T13:15:41+00:00'
---

## Summary

Declare Ticket Status values

## Semantics

In Queue is the queued stage and Active is the working stage. These
statuses belong to the Current Status Group. Done, Canceled, and
Resolved belong to the Complete Status Group. Both groups qualify as
Current revisions for Ticket selection and containment.

Tasks can finish Done or Canceled. Issues can finish Resolved or
Canceled. Standalone Ticket Assets can finish Done, Resolved, or
Canceled. Migrate existing Asset Status `complete` to `done`. Preserve
the ID, Version, and Updated At.

## Formal Manifest

```python anechoic-edsl
# Anechoic Python eDSL

from anechoic.model import Atom, Property, TicketAtom

class TicketAtomStatus(Property):
    name = 'Status'
    bearer = Atom.Header.State
    property.applies_to = (TicketAtom,)
    property.value.groups = {
        'in_queue': 'Current',
        'active': 'Current',
        'done': 'Complete',
        'canceled': 'Complete',
        'resolved': 'Complete',
    }
```
