---
atom_family: SPEC
atom_id: AN-S-1846
container:
  component: C58
tier: 3
context:
  template: action
  viewpoint: DOM/MTD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1846@7
state:
  status: ready
  version: 8
  updated_at: '2026-12-03T01:18:32.078407+00:00'
---
## Summary

Promote one Atom Draft

## Claim scope

Advance one selected Atom revision under the admitted Project Model.

## Claim

Before promotion, validate the complete Header and filename and derive
the destination from the Model.

When a revision first enters Current under the C111 predicate in
AN-S-1604, resolve each authored IS_REPLACEMENT_FOR target and the
same-ID Current predecessor. Select the Current revisions in the union
of the two sets. Archive each selected revision once in the same
recoverable file batch as promotion. Preserve historical targets.
Moving a revision from one Current status to another does not repeat
replacement.
Compare the candidate Summary with its same-ID predecessor. If the
Summary changed, allocate a new ID at Version 1. Inherited historical
Relations alone do not change identity.

Preserve Version and Updated At on an ordinary Status move. Return an
explicit error for a refused transition or verification failure. The
file receipt identifies verified paths and revisions. Projection
publication has a separate receipt.
