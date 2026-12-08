---
atom_family: SPEC
atom_id: AN-S-224
container:
  component: C16
tier: 2
context:
  viewpoint: QA
state:
  status: archived
  version: 20
  updated_at: 2026-10-27 19:59:29 +0400
---
## Summary

Reject imprecise relation in strict scope

# Reject imprecise relation in strict scope

## Test case

**Fixture:** add an unadmitted imprecise relation kind as an operative relation
**in** a strict scope.

**Expected result:** fail with the stable imprecise-relation-in-strict-scope
diagnostic **and** a non-zero exit.
