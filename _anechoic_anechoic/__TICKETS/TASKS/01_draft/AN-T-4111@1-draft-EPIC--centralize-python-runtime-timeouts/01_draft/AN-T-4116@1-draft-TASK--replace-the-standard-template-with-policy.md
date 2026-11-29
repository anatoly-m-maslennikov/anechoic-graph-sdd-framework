---
atom_family: TKT
atom_id: AN-T-4116
container:
  atom: AN-T-4111
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T09:20:36.830491+00:00'
---
## Summary

Replace the Standard Template with Policy

## Acceptance

Update the Model to use Policy as the Template for current Standards.
Migrate affected Current and Draft Atoms, carriers, and selectors.
Preserve stable Atom IDs, claim text, applicable scope, enforcement,
and archived revisions. Reconcile any rules that distinguish the
existing Policy and Standard Templates before promotion.

Verify the compiled Model and Static check bindings after migration.
Author the Python runtime timeout requirement as a Policy.
