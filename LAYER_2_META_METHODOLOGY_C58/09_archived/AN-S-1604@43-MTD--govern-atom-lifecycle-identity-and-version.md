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
  - AN-S-1604@42
state:
  status: archived
  version: 43
  updated_at: '2026-12-01T13:30:36+00:00'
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
revision can become Active. Ready may coexist with one Active revision.

A Ticket Draft can first become In Queue or Active. In Queue can advance
to Active. First publication replaces the prior Current revision. The
Complete Status Group contains Done, Canceled, and Resolved. Its revisions
remain Current for selection and containment. Tasks finish Done or
Canceled. Issues finish Resolved or Canceled. Standalone Assets can
finish Done, Resolved, or Canceled. Migrate Asset Status `complete` to
`done` while preserving ID, Version, and Updated At.

Allow Archive from any non-Archived Status. A Current Epic with an
unfinished Current descendant returns an error before any move.

## Compiled transition rules

The Formal Model Engine compiles the default rules below and the admitted
Project Config Atom rules into one generation. Publish a row for each
allowed edge with the Atom family, Template scope, operation, source
Status, and target Status. The operations are direct Status change and
Current Epic closure. Resolve all scopes before publishing. A Project
Config Atom can supply rules for admitted scopes and Statuses. Reject a
rule with an unknown scope or Status. A Status declaration alone adds
no transition.

Use the Task scope for Task, Epic, and Sub-Epic Tickets. Use the Issue
scope for declared Issue Templates. Distinguish standalone Ticket Assets
from Assets that have an Atom Container when selecting the scope.
Apply the Ticket publication edges to each admitted Ticket scope. Treat
Archive as a direct edge from any admitted Status other than Archived
and apply the separate containment preconditions below. An edge absent
from the compiled rules is refused.

```toml
[direct.spec]
draft = ["ready", "active"]
ready = ["active"]

[direct.ticket]
draft = ["in_queue", "active"]
in_queue = ["active"]

[direct.task]
active = ["done", "canceled"]
done = ["active"]
canceled = ["active"]

[direct.issue]
active = ["resolved", "canceled"]

[direct.standalone_ticket_asset]
active = ["done", "resolved", "canceled"]

[epic_closure.task]
in_queue = ["canceled"]
active = ["canceled"]
```

Epic closure applies the closure edges only to Current descendant Tasks.
It preserves Complete descendants. For Project-added nonterminal Task
Statuses, the compiled Model must admit the closure edge to Canceled
before the Tool can close an Epic with such a descendant.

## Planning Ticket containment

A containment operation on a Current Ticket affects only Current
contained Tickets. Preserve the Draft and archived carriers and their
links. When a Current Epic closes to Done or Canceled, cancel unfinished
Current descendant Tasks at every depth. Preserve completed descendants.
When a Current Epic replacement receives a new ID, move and rebind its
direct Current children and preserve deeper Container links.

A unique Draft Epic can own a new Draft Task if no Current Epic exists.
On first publication of a Draft Epic, advance eligible Draft
descendants under the Model. Preserve replacement Drafts for separate
publication. When a Draft Task publishes separately, place it under
the Current owner's actual companion path.
