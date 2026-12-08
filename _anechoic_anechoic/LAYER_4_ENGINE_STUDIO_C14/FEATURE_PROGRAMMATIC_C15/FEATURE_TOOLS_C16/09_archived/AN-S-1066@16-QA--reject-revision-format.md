---
atom_family: SPEC
atom_id: AN-S-1066
container:
  component: C16
tier: 2
context:
  viewpoint: QA
state:
  status: archived
  version: 16
  updated_at: 2026-10-24 11:58:20 +0400
---
## Summary

Reject revision format

# Reject revision format

## Test case

**Fixture:** give one Atom an invalid version-and-timestamp revision format.

**Expected result:** fail with the stable revision-format diagnostic **and** a non-zero exit.
