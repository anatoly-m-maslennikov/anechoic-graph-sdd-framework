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
  - AN-S-5254@7
  ANSWERS:
  - AN-S-5250@4
state:
  status: active
  version: 8
  updated_at: '2026-12-01T17:35:54+00:00'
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
a staging result from another generation. Require evidence that the
staging snapshot covers the full candidate set for each lookup and is
current for the Project source state. Reading one matching file alone
cannot establish that its selector is unique.
The Tool validates supplied Draft fields using that schema. It allows
omission of promotion-only fields. For promotion, validate the complete
candidate Header and Content and check the actual and destination naming
and placement.

Read the global `atom_lifecycle.read_mode` setting. Use `filesystem`
by default. Use `database` to search the database. Database search uses the actual carrier filename and path in
Project staging tables. Open that carrier directly. Return an error when
the selected mode cannot establish one matching revision or when the
carrier no longer matches. Do not fall back to another lookup mode.
Apply the selectors in AN-S-5255 in both modes. For a bare ID with multiple revisions, select the unique Active
revision or, if none, the unique Ready SPEC or In Queue Ticket. If
neither priority resolves the selection, return an ambiguity error.
For `ID@Version` or separate ID and Version inputs, require one match
across all Statuses. For `ID@Version-draft`, restrict the search to Draft.

### Create Update Atom

With no source ID, create a Draft with a fresh ID at Version 1.
With a source ID, Revise by default. Start from the selected revision,
overlay the supplied fields, keep its ID, and use the highest occupied
Version plus one. Add the exact source to IS_REPLACEMENT_FOR.
Copy requires a source and creates an independent Draft with a fresh
ID at Version 1. Inherit the source's authored fields and Relations
before applying the requested changes. Edit also requires a source.
Reject a request that combines Copy and Edit.

For a new ID, scan filenames in the Project for the requested Atom
family. Extract their numeric ID suffixes and allocate the maximum
plus one, starting at 1 if there are no matches. Read no Headers for
ID allocation. For Version allocation, scan the selected ID across
all Statuses. Read a matching Header only when its filename omits
the Version. A Draft edit keeps its ID and Version. A Current Asset edit changes Content in place and preserves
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
Use its actual companion path. The Workflow determines which children
receive a new Status or Container. The carrier placement rule also
applies when a Current Ticket keeps its ID and its companion path
changes. If a Draft still names a
replaced Epic ID with no Current revision, return an error. The caller
can edit the Draft's Container to use the new Epic ID and retry.

### Effects and receipts

Keep source preconditions, ID and Version allocation, and all file
effects under the same Project write guard. Recover any interrupted
batch before accepting new writes. Before applying effects, verify
each source carrier against its pinned identity, path, and digest.
Include replacements and contained carriers. Check both destination
Revision references and filenames.

Retry an Archive collision at the next free Version, up to 100 Version
increases. For a retry, skip Versions occupied by the same ID in any
Status. Return both exact references. Report other collisions as errors.
Stage related changes together and verify the Header, Content,
filename, and path of every result before commit. Verify recovery of
the original files after a failed write or readback. If recovery cannot
be verified, return an error with the uncertain paths and require
recovery before another write. Report the verified source result
separately from projection publication. Use the internal Revision
bindings in AN-S-5255 for receipts and replacements.
