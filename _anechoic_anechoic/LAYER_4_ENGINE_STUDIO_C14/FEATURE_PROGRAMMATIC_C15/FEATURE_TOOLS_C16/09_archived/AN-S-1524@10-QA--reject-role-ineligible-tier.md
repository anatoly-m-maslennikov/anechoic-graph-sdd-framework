---
atom_family: SPEC
atom_id: AN-S-1524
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

Reject role ineligible tier

# Reject role ineligible tier

## Test case

**Fixture:** give a tier-classified RMED Atom a tier unavailable **to** its Content role.

**Expected result:** fail with the stable role-ineligible-tier diagnostic **and** a non-zero exit.
