---
atom_family: SPEC
atom_id: AN-S-1604
container:
  component: C58
tier: 2
context:
  lens: DOM/MTD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1604@44
state:
  status: active
  version: 45
  updated_at: '2026-12-01T17:35:54+00:00'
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

Validate supplied Draft fields against the pinned Project Model. A Draft
may omit promotion-only fields. Check the complete candidate and carrier
before promotion. A SPEC Draft can become Ready or Active. A Ready
revision can become Active or return to Draft. Ready may coexist with
one Active revision.

A Ticket Draft can first become In Queue or Active. In Queue can advance
to Active or return to Draft. First publication replaces the prior
Current revision. The
Complete Status Group contains Done, Canceled, and Resolved. Its revisions
remain Current for selection and containment. Tasks finish Done or
Canceled. Issues finish Resolved or Canceled. Standalone Assets can
finish Done, Resolved, or Canceled. Migrate Asset Status `complete` to
`done` while preserving ID, Version, and Updated At.

Allow Archive from any non-Archived Status. A Current Epic with an
unfinished Current descendant returns an error before any move.

## Model authority

AN-S-5256 owns allowed transitions and final Statuses under Ontology.
AN-S-5257 owns the Workflow effects for admitted transitions. The
Formal Model Engine publishes the applicable rules in one Project
generation. The Tools validate and apply those rules.

## Planning Ticket containment

A containment operation on a Current Ticket affects only Current
contained Tickets. Preserve the Draft and archived carriers and their
links. When a Current Task closes to Done or Canceled, cancel
unfinished Current descendant Tasks at every depth, including under
Epics and Sub-Epics. Preserve the Statuses of Complete descendants.
When a Current Epic replacement receives a new ID, move and rebind its
direct Current children and preserve deeper Container links.

A unique Draft Epic can own a new Draft Task if no Current Epic exists.
On first publication of a Draft Epic, advance eligible Draft
descendants under the Model. Preserve replacement Drafts for separate
publication. When a Draft Task publishes separately, place it under
the Current owner's actual companion path.
