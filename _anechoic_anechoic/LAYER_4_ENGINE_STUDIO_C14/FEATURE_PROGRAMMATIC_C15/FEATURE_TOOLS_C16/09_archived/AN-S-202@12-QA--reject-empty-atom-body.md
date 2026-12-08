---
atom_family: SPEC
atom_id: AN-S-202
container:
  component: C16
tier: 4
context:
  viewpoint: QA
state:
  status: archived
  version: 12
  updated_at: 2026-10-24 00:28:02 +0400
---
## Summary

Reject empty Atom body

# Reject empty Atom body

## Test case

**Fixture:** remove the claim body below the H1.

**Expected result:** fail with the stable empty-Atom-body diagnostic **and** a non-zero exit.
