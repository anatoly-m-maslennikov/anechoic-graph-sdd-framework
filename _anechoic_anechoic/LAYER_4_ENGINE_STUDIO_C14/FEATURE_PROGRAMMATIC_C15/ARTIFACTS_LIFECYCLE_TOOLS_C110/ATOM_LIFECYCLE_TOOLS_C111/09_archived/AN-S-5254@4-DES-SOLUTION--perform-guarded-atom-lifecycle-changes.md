---
atom_family: SPEC
atom_id: AN-S-5254
container:
  component: C111
tier: 0
context:
  template: solution
  lens: DES
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5254@3
  ANSWERS:
  - AN-S-5250@2
state:
  status: archived
  version: 4
  updated_at: '2026-12-01T16:30:03+00:00'
---
## Summary

Perform guarded Atom lifecycle changes

## Claim

### Model and source selection

Use the Project prefix supplied by the Backend as the Project ID. Resolve
it to exactly one admitted Project in the runtime. Return an error if
it cannot be resolved. Scope each lookup, cache entry, file effect, and
receipt to that Project. Pin one compiled Model generation. Read its schemas,
Status transitions, and Component and placement facts through C112.
Return an error when the required facts are unavailable.
The Tool validates supplied Draft fields using that schema. It allows
omission of promotion-only fields. For promotion, validate the complete
candidate Header and Content and check the actual and destination naming
and placement.

Read the global `atom_lifecycle.read_mode` setting. Use `filesystem`
by default. Use `database` to search the database. Database search uses the actual carrier filename and path in
Project staging tables. Open that carrier directly. Return an error when
the selected mode cannot establish one matching revision or when the
carrier no longer matches. Apply the selectors in AN-S-5255 in both
modes. For a bare ID with multiple revisions, select the unique Active
revision or, if none, the unique Ready SPEC or In Queue Ticket. If
neither priority resolves the selection, return an ambiguity error.
For `ID@Version` or separate ID and Version inputs, require one match
across all Statuses. For `ID@Version-draft`, restrict the search to Draft.

### Create Update Atom

Under the Project write guard, allocate a fresh ID at Version 1 for
Create. Revise under the same ID and use the highest occupied Version
plus one. Add the exact source to IS_REPLACEMENT_FOR. Give a Copy its own
ID at Version 1. Inherit authored Relations and apply requested changes.

Allocate IDs from filenames. For Version allocation, read a matching
Header only if its filename omits the Version. A Draft edit keeps its ID
and Version. A Current Asset edit changes Content in place and preserves
its Summary, ID, Version, and path. Check the expected Updated At when
supplied. Initialize Updated At for a new Draft and refresh it only for
an actual edit. Read back and compare Header, Content, filename, and path.

### Change Atom Status

Apply only transitions admitted by the pinned Model under AN-S-1604.
AN-S-1928 describes the legacy routing profile. Use one recoverable
file operation for the direct Tool and its selected effects.

Preserve Version and Updated At during an ordinary Status move. Follow
AN-S-1846 for
replacement. SPEC Ready preserves Active and archives a superseded Ready
revision. SPEC activation and first Ticket publication archive eligible
predecessors. A changed Summary against the applicable same-ID
predecessor requires a new ID at Version 1. An inherited historical
Relation alone does not change identity.

Use the actual companion path of the owning Ticket. A unique Draft Epic
may own a new Draft Task when no Current Epic exists. When a Draft Epic
first becomes Current, advance eligible Draft descendants under the
Model. Preserve replacement Drafts for separate publication.

A containment operation on a Current Ticket moves or changes only
Current contained Tickets. Preserve the paths and Container links of
Draft and archived carriers. When a Draft Task is promoted separately,
resolve the Current owner again and use its actual companion path.
If the Draft still names a replaced Epic ID with no Current revision,
return an error. The caller can edit the Draft's Container to use the
new Epic ID and retry.
Current selection includes In Queue, Active, and the Complete Status
Group. Closing an Epic cancels unfinished Current descendant Tasks at
every depth. Archive refuses before writing if a Current Epic has an
unfinished Current descendant. When a Current Epic gets a new ID,
rebind only its direct Current children and preserve deeper links.

Tasks finish Done or Canceled. Issues finish Resolved or Canceled.
Standalone Ticket Assets can finish Done, Resolved, or Canceled.
Migrate the former Asset Status `complete` to `done` while preserving ID,
Version and Updated At. Update the Header and carrier placement together.

### Effects and receipts

Retry an Archive collision at the next free Version, up to 100 Version
increases. Return both exact references. Report other collisions as
errors. Stage related changes together and verify each carrier before
commit. Restore the original files after a failed write or readback.
Recover interrupted writes under the next Project guard. Report the
verified source result separately from projection publication.
