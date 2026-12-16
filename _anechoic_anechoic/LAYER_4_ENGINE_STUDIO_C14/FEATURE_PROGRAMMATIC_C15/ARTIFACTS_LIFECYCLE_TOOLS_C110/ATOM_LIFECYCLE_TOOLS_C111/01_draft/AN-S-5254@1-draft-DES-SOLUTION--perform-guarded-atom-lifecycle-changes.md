---
atom_family: SPEC
atom_id: AN-S-5254
container:
  component: C111
tier: 0
context:
  template: solution
  viewpoint: DES
relations:
  ANSWERS:
  - AN-S-5250@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T00:14:00+00:00'
---
## Summary

Perform guarded Atom lifecycle changes

## Claim

### Prose Claim

Get Current Template schemas and Structure from the admitted Project
catalog through the Database Read-only Adapter. Database mode can
resolve a source from indexed facts. Read its actual Header and Content
under the write guard. Use file lookup if the projection cannot
establish the exact revision.

Create a new Draft at Version 1 when there is no input ID. A Revision keeps the ID, uses the next occupied Version, and names its exact source under IS_REPLACEMENT_FOR. A Copy uses a new ID and inherits authored Relations. An edit requires an exact Draft reference and keeps its ID and Version. Check the expected Updated At when the caller supplies it. Change Updated At only when an edit changes the Draft.

Use filenames to allocate IDs and Versions. Read Headers only when a matching filename omits its Version. Hold the Project write guard across selection, allocation, publication, and readback.

Resolve the Atom Role and Status move using the checked policy exported
from the compiled C213 Canonical Model. Require an explicit promotion
destination. Translate Current carrier tokens at the storage boundary.
Preserve Atom ID, Version, Content and Updated At on a Status move.
Apply the Model's revision-validation and replacement flags before
writing. Archive the selected predecessors with their existing identities.

Move companion files with their parent and preserve descendant Statuses.
An unfinished descendant does not block parent archival.

Return a collision error without reallocating the revision or replaying
the operation. Stage related writes and companion moves together.
Verify changed carriers before committing. The existing File Writer
restores staged files on failure and recovers interrupted writes under
the next Project guard.

The Backend routes lifecycle requests directly to the Tools. C75 validates a candidate formal declaration before its file write. A source receipt confirms saved files. A publication receipt separately confirms that the projection can answer queries for those files.
