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
  updated_at: '2026-12-01T17:01:42+00:00'
---
## Summary

Compile and publish the Atom lifecycle Model

## Work

Start after AN-T-4198. Extend C75 to compile the Continuant schemas,
Allowed Transitions AN-S-5256, and admitted Project Config Atoms. Publish
validation facts, allowed transitions, and final Statuses together in
one database generation for the selected Project. Give the
Programmatic L0 Database Read-only Library access to those facts. When
Transition Workflows AN-S-5257 are admitted, bind them to their edges
in the same Project Model generation. Validate the internal Revision
binding in receipts and Relations under AN-S-5255.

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
- All four forms compile to their declared Relations and validate
  their endpoint types. Reversing the endpoints and using the inverse
  operator gives the same fact. The `Atom@Version` selector remains
  distinct from the `@>` operator.
- AN-S-3160 compiles as one claim. The left operand is an Atom Revision.
  The right operand is a Markdown Carrier with YAML frontmatter.
- Reject mixed-generation search facts, stale Revision bindings, and
  a partial generation that lacks a required Transition Workflow.
- The cutover plan orders the existing Asset complete-to-done migration
  before admitting a generation that rejects the former Status.
