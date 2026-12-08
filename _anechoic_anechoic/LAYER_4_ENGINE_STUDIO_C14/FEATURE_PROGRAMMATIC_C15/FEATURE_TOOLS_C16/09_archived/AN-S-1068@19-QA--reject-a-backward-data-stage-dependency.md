---
atom_family: SPEC
atom_id: AN-S-1068
container:
  component: C16
tier: 2
context:
  viewpoint: QA
state:
  status: archived
  version: 19
  updated_at: 2026-10-26 00:46:35 +0400
---
## Summary

Reject a backward data-stage dependency

# Reject a backward data-stage dependency

## Test case

**Fixture:** add one generated-data dependency that moves backward.

**Expected result:** fail with the stable data-stage-direction diagnostic **and** a non-zero exit.
