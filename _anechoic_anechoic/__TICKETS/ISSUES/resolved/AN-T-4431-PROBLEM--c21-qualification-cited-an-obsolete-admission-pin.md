---
atom_family: TKT
atom_id: AN-T-4431
container:
  component: C21
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C21
  path: Project Structure.components
  relation: affects
---

## Summary

C21 qualification cited an obsolete admission pin

## Claim

### Prose Claim

C21 reported two failing cases against the old AN-S-5186 revision. The exact pinned revision, AN-S-5186@6, is archived and the current admission declaration is @7. The original pin mismatch is retired. The prior two tests were not rerun in this review.

## Evidence

- @thread:thr_zrp3timzga#msg=724

## Resolution criteria

The C21 qualification suite selects the admitted AN-S-5186 revision and records passing targeted tests.
