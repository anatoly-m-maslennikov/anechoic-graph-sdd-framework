---
atom_family: SPEC
atom_id: AN-S-1604
container:
  component: C58
tier: 2
context:
  viewpoint: DOM/MTD
state:
  status: active
  version: 41
  updated_at: '2026-12-01T00:34:12.517512+00:00'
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
Active. One Ready revision can coexist with the Active revision. Check
the complete applicable requirements before publication.

A Ticket Draft can first become In Queue or Active. A queued Ticket can
become Active. Both publication paths replace the prior Current revision.
Planning Tasks finish Done or Canceled. Issues finish Resolved or
Canceled. A standalone Asset can become Complete.

Allow Archive from any non-Archived Status. An Epic with a nonterminal
descendant returns an error before any move.

## Planning Ticket containment

Keep contained Files with their owning Carrier. Promote admitted lower
Status Tasks with their parent. Keep replacement Drafts for their own
publication. When an Epic closes to Done or Canceled, cancel unfinished
descendant Tasks at every depth, including Draft-only Tasks. Preserve
Done and Canceled Tasks and their historical revisions. If an Epic
replacement receives a new ID, rebind its direct children.
