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
  ANSWERS:
  - AN-S-5250@1-draft
state:
  status: draft
  version: 1
  updated_at: '2026-12-02T11:19:51.728399+00:00'
---
## Summary

Perform guarded Atom lifecycle changes

## Claim

### Prose Claim

Apply the rules in AN-T-4172. Get current Template schemas, transitions, and Structure from a pinned Project catalog through the Programmatic L0 Database Read-only Adapter. Database mode can resolve a source from indexed facts. Read its actual Header and Content under the write guard. Use file lookup if the projection cannot establish the exact revision.

Create a new Draft at Version 1 when there is no input ID. A Revision keeps the ID, uses the next occupied Version, and names its exact source under IS_REPLACEMENT_FOR. A Copy uses a new ID and inherits authored Relations. A Draft edit requires an exact Draft reference and keeps its ID and Version. A Current Ticket Asset edit requires its exact reference and keeps its Summary, path, ID, and Version. Untyped legacy Draft Assets are ineligible for edits. Check the expected Updated At when the caller supplies it. Change Updated At only when an edit changes the Draft.

Use filenames to allocate IDs and Versions. Read Headers only when a matching filename omits its Version. Hold the Project write guard across selection, allocation, publication, and readback.

Bind Current direct Status admission to one committed C59 lifecycle catalog and Atom source generation for the selected Project. Bind each source path and hash.

For a Project Model, use the Project-owned Current AN-S-1604 and AN-S-1831 carriers for the direct rule. Bind Current AN-S-2125, AN-S-4913, and AN-S-4914 to the active Model for Status membership.

For the reviewed C75 Model, require the versioned Framework Status authority in AN-S-3395@17. Read its published installation digest and exact delivered carrier pins through C59. Ask C75 to verify that authority again under the Project write guard. Record the Framework evidence under its own owner in the receipt.

Use the existing direct C111 transition decision with the admitted Status values.

Reject missing, ambiguous, changed, stale, or wrong-Project Status authority. Recheck the binding and source hashes under the Project write guard before effects.

Apply a Status transition only when the Project Model admits it. Preserve Version and Updated At on ordinary Status moves. Validate the Header and filename before publication. On publication, archive the eligible predecessors, including an existing Active or Current revision of the same ID. A Summary change can allocate a new ID at Version 1. A historical replacement does not cause an identity change by itself.

Use an Epic's actual companion folder for Tasks. If the Epic has no Current revision, a unique Draft may own a new Draft Task. Reject direct Epic archival while its tree has a nonterminal descendant. On Done or Canceled, cancel unfinished descendant Tasks at every depth. When replacement gives an Epic a new ID, move the children and update their direct Container references.

Retry Archive filename conflicts at the next free Version, up to 100 Version increases. Return both references. Report other collisions explicitly. Stage related writes and companion moves together. Verify changed carriers before committing. Restore the original files after a failed write or readback. Recover interrupted writes under the next Project guard.

The Backend routes lifecycle requests directly to the Tools. C75 validates a candidate formal declaration before its file write. A source receipt confirms saved files. A publication receipt separately confirms that the projection can answer queries for those files.
