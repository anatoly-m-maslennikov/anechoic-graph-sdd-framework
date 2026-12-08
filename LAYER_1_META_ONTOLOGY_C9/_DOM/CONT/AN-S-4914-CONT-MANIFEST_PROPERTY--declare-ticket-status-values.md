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
  viewpoint: DOM/CONT
state:
  status: active
  version: 6
  updated_at: '2026-12-01T00:34:12.517512+00:00'
---

## Summary

Declare Ticket Status values

## Semantics

In Queue is the queued Current stage. Active is the working Current stage. Ticket outcomes also belong to Current. Standalone
Ticket Assets can use `complete`. A Project can add Current statuses.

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
        'done': 'Current',
        'canceled': 'Current',
        'resolved': 'Current',
        'complete': 'Current',
    }
```
