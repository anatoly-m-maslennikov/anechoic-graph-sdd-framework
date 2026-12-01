---
atom_family: SPEC
atom_id: AN-S-1846
container:
  component: C58
tier: 3
context:
  template: action
  lens: DOM/MTD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1846@7
state:
  status: active
  version: 8
  updated_at: '2026-12-01T17:35:54+00:00'
---
## Summary

Promote one Atom Draft

## Claim scope

Advance one selected Atom revision under the admitted Project Model.

## Claim

Before promotion, validate the complete Header and filename and derive
the destination from the Model. When sending a SPEC Draft to Ready,
preserve the Active revision and archive the superseded Ready revision.

At SPEC activation or first Ticket publication, resolve every
IS_REPLACEMENT_FOR target and include the existing same-ID Active SPEC
or Current Ticket revision, if present. Deduplicate the resolved
predecessors. Compare the candidate's authored Summary with each
same-ID predecessor's authored Summary, including resolved Archived
revisions. If any differ, allocate a new ID at Version 1. Preserve
the ID if all match or if there is no same-ID predecessor. A Relation
to a different Atom ID does not affect this comparison.

Archive each resolved predecessor that is still live in the same
recoverable file batch, including the same-ID Active or Current
revision. Preserve already Archived predecessors.

Preserve Version and Updated At on an ordinary Status move. Return an
explicit error for a refused transition or verification failure. The
file receipt identifies verified paths and revisions. Projection
publication has a separate receipt.
