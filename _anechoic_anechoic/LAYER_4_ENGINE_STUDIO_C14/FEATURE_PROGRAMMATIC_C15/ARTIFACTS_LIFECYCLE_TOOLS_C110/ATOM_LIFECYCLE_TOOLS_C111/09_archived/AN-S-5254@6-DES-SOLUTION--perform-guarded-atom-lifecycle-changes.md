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
  - AN-S-5254@5
  ANSWERS:
  - AN-S-5250@4
state:
  status: archived
  version: 6
  updated_at: '2026-12-01T17:01:41+00:00'
---
## Summary

Perform guarded Atom lifecycle changes

## Claim

### Model and source selection

Use the Project prefix supplied by the Backend as the Project ID. Resolve
it to exactly one admitted Project in the runtime. Return an error if
it cannot be resolved. Scope each lookup, cache entry, file effect, and
receipt to that Project. Pin one compiled Model generation. Read its schemas,
Status transitions, Transition Workflows, and Component and placement
facts through C112.
Return an error when the required facts are unavailable.
Use that same Project and generation for database source lookup. Refuse
a staging result from another generation. Before applying effects,
verify the selected carrier against its pinned identity and digest.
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
an actual edit. A unique Draft Epic can own a new Draft Task when no
Current Epic exists. Read back and compare Header, Content, filename,
and path.

### Change Atom Status

Apply only edges admitted by the pinned Allowed Transitions Manifest
AN-S-5256. Resolve the applicable Transition Workflow under AN-S-5257
and plan its effects before writing. Return an error if either Occurrent
Manifest is unavailable in the pinned generation. Apply the selected
file effects in one recoverable operation. AN-S-1928 applies to the legacy
profile.

Preserve Version and Updated At during an ordinary Status move. Select
a Ticket Container by its unique Current revision, including Complete.
Use its actual companion path. A Draft-only Epic can own a new Draft
Task when there is no Current owner. If a Draft still names a
replaced Epic ID with no Current revision, return an error. The caller
can edit the Draft's Container to use the new Epic ID and retry.

### Effects and receipts

Retry an Archive collision at the next free Version, up to 100 Version
increases. Return both exact references. Check destination Revision
references and filenames before writing. Report other collisions as
errors. Stage related changes together and verify each carrier before
commit. Restore the original files after a failed write or readback.
Recover interrupted writes under the next Project guard. Report the
verified source result separately from projection publication. Use the
internal Revision bindings in AN-S-5255 for receipts and replacements.
