---
atom_family: TKT
atom_id: AN-T-4199
container:
  atom: AN-T-4198
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T14:12:20.010430+00:00'
---
## Summary

Give each Project a stable Manifest ID

## Work

Require a short, stable `project_id` in each Project Manifest.
Define its token format, allocation, uniqueness check, and migration.
Assign existing Projects an ID once and preserve it across changes to
the Project name, Atom prefix, mount path, or Manifest revision.

Use the ID for Project selection, routing, and persistent database
identity. Keep the existing instance or mount binding for access to
one running Project. Treat the name as a display value and the prefix
as a Project-local Atom naming setting. Different Projects can share
a name or prefix. Resolve an Atom Ref in its selected Project.

Define how to handle a copied Project and duplicate ID claims. Preserve
existing data and Atom history during migration. Define the policy for
resolving existing Refs after changing a Project prefix.

## Definition of Done

- Admit two mounted Projects with distinct IDs and the same prefix.
  Query and update the same local Atom Ref in each Project independently.
- Change a Project name and prefix, then move its root. Verify that its
  Manifest ID and persistent data remain associated with that Project.
- Report duplicate ID claims and prevent ambiguous routing.
- Record the exact candidate and a successful C63 Local Release.
