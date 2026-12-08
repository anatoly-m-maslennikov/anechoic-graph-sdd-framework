---
atom_family: SPEC
atom_id: AN-S-220
container:
  component: C16
tier: 2
context:
  viewpoint: QA
state:
  status: archived
  version: 23
  updated_at: 2026-10-25 17:32:27 +0400
---
## Summary

Reject authority cycle

# Reject authority cycle

## Test case

**Fixture:** add one `child_of` edge that closes a cycle.

**Expected result:** fail with the stable authority-cycle diagnostic **and** a non-zero exit.
