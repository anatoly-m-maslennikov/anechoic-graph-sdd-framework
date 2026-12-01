---
atom_family: SPEC
atom_id: AN-S-1817
container:
  component: C58
tier: 4
context:
  lens: DOM/MTD
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1817@25
state:
  status: active
  version: 26
  updated_at: '2026-12-01T17:43:10+00:00'
---
## Summary

Verify Atom lifecycle Version and Updated At

## Claim

### Prose Claim

This Evaluation checks persisted Atom lifecycle Version and Updated At against AN-S-1604 and AN-S-2589, using source carrier bytes and readback as evidence. Journal recording is independent and is not an acceptance gate for a verified lifecycle effect.

## Details

### Test cases and acceptance criteria

- For each admitted in-place edit, read back the carrier. Verify requested changes, preserve omitted properties and Version, and confirm Updated At equals the edit time. Verify a no-op retains Version and Updated At.
- Change a Current Status and archive a Current Atom. Verify the saved
  Status, derived path, unchanged Version, and unchanged Updated At.
  For an Archive collision, verify the next free Version and both exact
  references. Verify unrelated Content and the Atom ID are preserved.
- Create a fresh Draft. Verify ID allocation uses the greatest numeric
  filename suffix for its family plus one, with zero Header reads.
  For a revision Draft, verify the same ID and the highest occupied
  Version plus one. An ordinary promotion retains Version and
  Updated At.
- Verify a Draft may hold a changed Summary. On activation or first
  Ticket publication, compare every resolved same-ID predecessor under
  AN-S-1846. A differing Summary requires a new ID at Version 1.
  Archive each live predecessor once and preserve Archived targets.
- Verify SPEC Draft to Ready preserves Active and archives a superseded
  Ready revision. Check refused transitions under AN-S-5256 and the
  Workflow effects under AN-S-5257.
- Compare persisted source bytes and readback to the requested changes; reject mismatched properties, identity, Version, Updated At, Status, or preservation of unrelated data. Record actual partial effects on a failed effect. A missing or failed Journal observation alone does not fail a verified effect.

Move a Carrier without editing its Atom and verify that Updated At is preserved. This Evaluation does not establish that a runtime execution occurred.
