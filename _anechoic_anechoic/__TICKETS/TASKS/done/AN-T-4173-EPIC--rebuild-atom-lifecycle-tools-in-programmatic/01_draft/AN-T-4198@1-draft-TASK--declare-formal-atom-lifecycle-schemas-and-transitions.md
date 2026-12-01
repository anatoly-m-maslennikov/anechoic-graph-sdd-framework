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
  updated_at: '2026-12-01T13:42:42+00:00'
---
## Summary

Declare formal Atom lifecycle schemas and transitions

## Work

Define the formal subtype scopes for Tasks, Issues, and Ticket Assets.
Cover Analysis Report, Work Log, and Spec Proposal alongside Work
Report. Define Draft field validation and full promotion validation.
Make the AN-S-1604@43 transition rules and the AN-S-4914@7 Status
Groups available to the Formal Model Engine. Include admitted Project
Config Atom rules.

## Definition of Done

- The Model resolves each admitted Ticket Template to its subtype and
  distinguishes standalone Assets from contained Assets.
- Lean checks subtype-specific direct transitions, the separate Current
  Epic closure edges, and rejection of unsupported transitions.
- Complete has Done, Canceled, and Resolved. The former Asset Status
  complete is outside the new domain. Identify the source migration
  required before the new generation is admitted.
