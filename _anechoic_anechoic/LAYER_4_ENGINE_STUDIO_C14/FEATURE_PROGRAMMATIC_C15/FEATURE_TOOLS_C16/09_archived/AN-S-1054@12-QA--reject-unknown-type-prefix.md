---
atom_family: SPEC
atom_id: AN-S-1054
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

Reject unknown Type prefix

# Reject unknown Type prefix

## Test case

**Fixture:** replace the filename Type prefix with an unregistered four-character prefix.

**Expected result:** fail with the stable unknown-Type-prefix diagnostic **and** a non-zero exit.
