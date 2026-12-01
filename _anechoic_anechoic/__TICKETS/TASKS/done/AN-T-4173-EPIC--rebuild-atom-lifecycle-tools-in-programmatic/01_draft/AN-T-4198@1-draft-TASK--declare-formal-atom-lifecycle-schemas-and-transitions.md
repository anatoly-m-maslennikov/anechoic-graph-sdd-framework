---
atom_family: TKT
atom_id: AN-T-4198
container:
  atom: AN-T-4173
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T14:13:17+00:00'
---
## Summary

Declare formal Atom lifecycle schemas and transitions

## Work

Define the Continuant subtype scopes for Tasks, Issues, and Ticket
Assets. Cover Analysis Report, Work Log, and Spec Proposal alongside
Work Report. Define the constraints on supplied Draft fields and on
complete candidates for promotion.

Add the Ontology-owned Occurrent Lifecycle Manifest. The working key is
`manifest_lifecycle` and the proposed lens is `DOM/OCC`. Define its
admission and placement rules. Move the allowed transitions from
AN-S-1604@43 into this Manifest and align them with AN-S-4914@7 and
admitted Project Config Atoms. Define which Statuses are final.

## Definition of Done

- Continuant schemas define valid states, templates, fields, and
  constraints. The Occurrent Manifest defines allowed transitions and
  final Statuses.
- The Model resolves each Ticket Template to its subtype and
  distinguishes standalone Assets from contained Assets.
- Archived has no outgoing transition. SPEC Ready and Ticket In Queue
  are the only sources of transitions to Draft.
- Lean checks the allowed transitions by subtype, the distinct Current
  Epic closure edges, and refusal of unsupported transitions.
- Complete groups Done, Canceled, and Resolved. Identify how to migrate
  the former Asset Status complete before admitting the new generation.
