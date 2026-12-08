---
atom_family: SPEC
atom_id: AN-S-1678
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 7
  updated_at: 2026-10-24 11:58:20 +0400
---
## Summary

Enable containment for Plan Atoms

# Summary

Enable containment for Plan Atoms

## Scope

Containment capability of Plan Atoms.

## Claim

`Atom/Content Role: Plan.Enabled Relations.Contains` **must** be True. a Plan Atom **may** contain other Plan Atoms.

## Details

Plan labels such as Epic, Task and Version do not create different containment Types. Containment is optional and can nest. This permission does not implement a Plan projection or replace other typed relations between Plans.
