---
atom_family: SPEC
atom_id: AN-S-224
container:
  component: C16
tier: 4
context:
  viewpoint: QA
state:
  status: archived
  version: 13
  updated_at: 2026-10-24 00:51:05 +0400
---
## Summary

Reject imprecise relation in strict scope

# Reject imprecise relation in strict scope

## Test case

**Fixture:** add `related_to` as an operative relation **in** a strict scope.

**Expected result:** fail with the stable imprecise-relation-in-strict-scope diagnostic **and** a non-zero exit.
