---
atom_family: SPEC
atom_id: AN-S-1519
container:
  component: C16
tier: 4
context:
  viewpoint: QA
state:
  status: archived
  version: 10
  updated_at: 2026-09-12 04:15:38 +0400
---
## Summary

Reject duplicate subject scope

# Reject duplicate subject scope

## Test case

**Fixture:** repeat one token **in** `subject_scopes`.

**Expected result:** fail with the stable duplicate-subject-scope diagnostic **and** a non-zero exit.
