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
  updated_at: '2026-12-01T14:13:17+00:00'
---
## Summary

Compile and publish the Atom lifecycle Model

## Work

Start after AN-T-4198. Extend C75 to compile the Continuant schemas,
Occurrent Lifecycle Manifests, and admitted Project Config Atoms. Publish
validation facts, allowed transitions, and final Statuses together in
one database generation for the selected Project. Give the
Programmatic L0 Database Read-only Library access to those facts.

## Definition of Done

- A read by Project prefix and generation yields the effective Draft
  and promotion validation facts, Template scopes, transition edges,
  and final Statuses. Project Config rules appear only in their own Project.
- Reject unknown scopes and Statuses, outgoing edges from a final
  Status, and unsupported returns to Draft before publication.
  Failed publication leaves the prior admitted generation readable.
- Lean and a compiler-to-database check verify that the published rules
  match the admitted Model. Verify two Projects and a generation change.
- The cutover plan orders the existing Asset complete-to-done migration
  before admitting a generation that rejects the former Status.
