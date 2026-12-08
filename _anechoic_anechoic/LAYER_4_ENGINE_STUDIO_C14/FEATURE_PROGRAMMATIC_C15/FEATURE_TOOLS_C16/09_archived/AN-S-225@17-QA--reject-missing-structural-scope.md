---
atom_family: SPEC
atom_id: AN-S-225
container:
  component: C16
tier: 2
context:
  viewpoint: QA
state:
  status: archived
  version: 17
  updated_at: 2026-10-24 11:58:20 +0400
---
## Summary

Reject missing structural scope

# Reject missing structural scope

## Test case

**Fixture:** remove one structural-scope folder required by Project Settings.

**Expected result:** fail with the stable missing-structural-scope diagnostic **and** a non-zero exit.
