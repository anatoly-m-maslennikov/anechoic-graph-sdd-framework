---
atom_family: TKT
atom_id: AN-T-4176
container:
  atom: AN-T-4173
priority: 2
context:
  template: task
  label: Task
state:
  status: done
  version: 1
  updated_at: '2026-11-30T21:33:58.431183+00:00'
---
## Summary

Write the Atom lifecycle Solution with the approved rules

## Work

Specify L2 Create Update Atom and L2 Change Atom Status using the Operator's rules in AN-T-4172 and the finalized review.

Cover file-only ID and Version allocation, exact selection from any allowed source Status, editing a Draft in place, independent copies with new IDs, and same-ID successors. Specify promotion, Summary identity changes, exact predecessor archival, the archive-only filename collision retry limit, and explicit errors.

Preserve Version and Updated At on ordinary Status moves. Check the full Header and filename before each promotion. Place Tasks in their Epic's companion folder on In Queue or Active promotion. Verify the resulting Content, filename, and path by reading the file after the operation. Cross-check both Contracts and the Manifest Boundaries.

## Depends on

AN-T-4175

## Completion Evidence

Solution AN-S-5254@1-draft answers AN-S-5250@1-draft and records guarded allocation, selection, replacement, Status changes, containment, readback, and separate publication. AN-S-1604, AN-S-1846, AN-S-1831, and AN-S-3289 record the governing lifecycle changes.
