---
atom_family: TKT
atom_id: AN-T-4199
container:
  atom: AN-T-4173
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T17:43:16+00:00'
---
## Summary

Compile and publish the Atom lifecycle Model

## Work

Start after AN-T-4198. Extend C75 to compile the Continuant schemas,
Allowed Transitions AN-S-5256, and admitted Project Config Atoms. Publish
validation facts, allowed transitions, and final Statuses together in
one database generation for the selected Project. Give the
Programmatic L0 Database Read-only Library access to those facts. Bind
Transition Workflows AN-S-5257 by effective scope and operation.
Keep any edge-only intermediate generation out of service for the
direct Tools. Update the Tools to consume the complete generation
and qualify them in both search modes. Validate the internal Revision
binding in receipts and Relations under AN-S-5255. Use AN-S-1817
and AN-S-1917 for the conformance cases. Record the exact Model
generation, Tool source, and verification receipts. Update the Tool
source binding to AN-S-5254 only after that source conforms.

Read and render the relation shorthand declared in AN-T-4198.

- `Atom Revision >> Carrier` means has carrier.
- `Carrier << Atom Revision` means is carrier for.
- `Atom @> Atom Revision` means has revision.
- `Atom Revision <@ Atom` means is revision for.

Use AN-S-3160 as the first formal claim that uses this notation. Its
single claim is `Atom Revision >> Markdown[YAML frontmatter]`.
AN-S-5255 owns the detailed Carrier encoding and placement rules.

## Definition of Done

- A read by Project prefix and generation yields the effective Draft
  and promotion validation facts, Template scopes, transition edges,
  and final Statuses. Project Config rules appear only in their own Project.
- Reject unknown scopes and Statuses, outgoing edges from a final
  Status, and unsupported returns to Draft before publication. Reject
  a Transition Workflow that refers to an edge the Model does not admit.
  Failed publication leaves the prior admitted generation readable.
- Lean and a compiler-to-database check verify that the published rules
  match the admitted Model. Verify two Projects and a generation change.
- Verify both Tools, both search modes, and exact SQL readback after
  projection admits the file effects. Cover direct versus closure
  edges, recursive cancellation for Tasks and Epics, same-ID
  companion moves, Epic rekey, preservation of Draft and Archived
  carriers, and rollback after failed readback.
- Verify the Summary comparison with multiple same-ID predecessors
  and with a selected Archived source. A differing same-ID Summary
  changes the ID. Different-ID history alone does not.
- Verify new IDs use the highest filename ID in the selected Project
  and family plus one, with zero Header reads for ID allocation.
- All four forms compile to their declared Relations and validate
  their endpoint types. Reversing the endpoints and using the inverse
  operator gives the same fact. The `Atom@Version` selector remains
  distinct from the `@>` operator.
- AN-S-3160 compiles as one claim. The left operand is an Atom Revision.
  The right operand is a Markdown Carrier with YAML frontmatter.
- Reject mixed-generation search facts, stale or incomplete staging
  coverage, stale Revision bindings, and a partial generation that
  lacks a required Transition Workflow.
- A new replacement Draft persists its exact predecessor binding.
  Verify predecessor moves and in-place edits across calls and after
  restart. Verify rejection of a reused slot with a different digest
  and resolution of legacy scalar targets.
- The cutover plan orders the existing Asset complete-to-done migration
  before admitting a generation that rejects the former Status.
