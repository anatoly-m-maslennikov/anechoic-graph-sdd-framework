---
atom_family: SPEC
atom_id: AN-S-1604
container:
  component: C58
tier: 2
context:
  viewpoint: DOM/MTD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1604@41
state:
  status: ready
  version: 42
  updated_at: '2026-12-03T01:18:12.706489+00:00'
---
## Summary

Govern Atom lifecycle identity and Version

## Claim

### Prose Claim

Initialize Updated At when creating a Draft. Edit an exact Draft in place
and preserve its ID and Version. Set Updated At when an edit changes the
Header or Content. A no-op or a Status-only move preserves Updated At.
An ordinary Status move preserves Version. An Archive filename collision
can use the next free Version and records both exact references.

Revise a selected revision under the same ID at one more than its highest
occupied Version. Copy gives the Draft a new ID at Version 1 and inherits
all authored Relations. A Current Ticket Asset can accept an in-place body
edit. Apply the Summary rule in AN-S-1846 at publication.

## Status transitions

A SPEC Draft can become Ready or Active. A Ready revision can become
Active. Check the complete applicable requirements before publication.

A Ticket Draft can first become In Queue or Active. A queued Ticket can
become Active.

For C111 lifecycle mutation, the Current statuses are Ready and Active
for SPEC, and In Queue and Active for Tickets. At most one revision of
each Atom ID can be Current under this predicate. Apply the same
replacement rule in AN-S-1846 on first entry to Current. Advancing the
same revision within Current preserves prior replacement effects. The
AN-S-4914 Model groups still govern reporting.
Planning Tasks finish Done or Canceled. Issues finish Resolved or
Canceled. A standalone Asset can become Complete.

Allow Archive from any non-Archived Status. An Epic with a nonterminal
descendant returns an error before any move.

## Planning Ticket containment

Keep contained Files with their owning Carrier. Promote admitted lower
Status Tasks with their parent. Keep replacement Drafts for their own
publication. When an Epic closes to Done or Canceled, cancel unfinished
descendant Tasks at every depth, including Draft-only Tasks. Preserve
Done and Canceled Tasks and their historical revisions. On C111 replacement, the successor Epic inherits the predecessor's complete
companion tree. This applies to the same Atom ID and to a different Atom ID
linked by IS_REPLACEMENT_FOR. Rebind direct children only when the ID changes.
For a destination occupied by another carrier, refuse the entire promotion
before effects.
