---
atom_family: SPEC
atom_id: AN-S-1604
container:
  component: C58
tier: 2
context:
  viewpoint: DOM/MTD
state:
  status: archived
  version: 40
  updated_at: '2026-11-28T09:21:26.937336+00:00'
---
## Summary

Govern Atom lifecycle identity and Version

## Claim

### Prose Claim

Initialize Updated At when creating an Atom revision. On every in-place edit, set Updated At to the edit time and retain the Atom ID and Version. This includes changes to Status during promotion or archival. A file-only move preserves Updated At. Archival preserves unrelated content and uses the archived Status and version-qualified reference.

Bind an edit Draft to the selected Current revision. Assign one more
than the greatest occupied Version for that Atom ID. Save later edits
in place and retain the Draft's ID and Version. A no-op also retains
Updated At. Apply the SPEC activation identity rule in AN-S-1846.

Edit a Current Atom through a Draft. A Current Ticket Asset can accept
in-place body edits. Preserve a descendant's Updated At when an ancestor
move leaves the descendant's Header and Content unchanged.

## Status transitions

A Draft can leave Content incomplete and always carries its Atom ID.
Check the complete applicable Atom requirements before finalizing it.
A SPEC Draft can become Ready, Active, or Archived. A Ready revision can
coexist with one Active revision of the same ID. Edit a Ready revision
through a Draft. On activation, archive the Active predecessors according
to AN-S-1846.

Validate a Project SPEC against its compiled Template in the destination
Status before publishing or activating it.

A Ticket moves from Draft to Backlog, then to In Queue. Work in progress keeps Status In Queue. Planning Tasks finish Done or Canceled. Issues finish Resolved or Canceled. A standalone Asset can become Complete.

A Project-defined Current Ticket Status can follow Backlog or a
working Status. It can lead to In Queue, another project-defined
working Status, or the applicable terminal Status. Ordinary
containment and publication rules still apply.

Apply the applicable replacement rule when archiving a replaced Atom.

## Planning Ticket containment

Keep the containment tree for any change. Move the companion folder with its Carrier.

When a parent moves from Draft to Backlog or In Queue, or from Backlog to In Queue, promote its contained planning Tickets with lower statuses. Preserve Assets, terminal statuses, and unpublished revisions of Tickets with a Current carrier.

When a parent becomes Done or Canceled, cancel every Current nonterminal descendant. Preserve the Status, Version, and history of terminal descendants. Reopening a Done or Canceled parent makes it In Queue and preserves the descendant tree and states.
