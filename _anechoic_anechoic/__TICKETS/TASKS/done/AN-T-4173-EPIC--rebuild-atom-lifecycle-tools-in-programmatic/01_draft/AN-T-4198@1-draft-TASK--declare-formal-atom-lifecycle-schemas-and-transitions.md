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
  updated_at: '2026-12-01T14:38:29+00:00'
---
## Summary

Declare formal Atom lifecycle schemas and transitions

## Work

Define the Continuant subtype scopes for Tasks, Issues, and Ticket
Assets. Cover Analysis Report, Work Log, and Spec Proposal alongside
Work Report. Define the constraints on supplied Draft fields and on
complete candidates for promotion.

Add the Ontology-owned Allowed Transitions and Transition Workflows
Templates under the proposed `DOM/OCC` lens. Define their admission and
placement rules. Author the Allowed Transitions Manifest first. Move
the rules from AN-S-1604@43 into it and align them with AN-S-4914@7 and
admitted Project Config Atoms. Declare which Statuses are final.

Declare the two relation shorthand pairs in the Formal Model:

- `Atom Revision >> Carrier` means has carrier. `Carrier << Atom Revision`
  means is carrier for.
- `Atom @> Atom Revision` means has revision. `Atom Revision <@ Atom`
  means is revision for.

## Definition of Done

- Continuant schemas define valid states, templates, fields, and
  constraints. Allowed Transitions defines the admitted edges and final
  Statuses. Transition Workflows can bind domain logic to admitted edges.
- The Model resolves each Ticket Template to its subtype and
  distinguishes standalone Assets from contained Assets.
- Each shorthand pair describes one Relation with a forward and inverse
  form. The Carrier relation has an Atom Revision endpoint.
- Archived has no outgoing transition. SPEC Ready and Ticket In Queue
  are the only sources of transitions to Draft.
- Lean checks the allowed transitions by subtype, the distinct Current
  Epic closure edges, and refusal of unsupported transitions.
- Complete groups Done, Canceled, and Resolved. Identify how to migrate
  the former Asset Status complete before admitting the new generation.
