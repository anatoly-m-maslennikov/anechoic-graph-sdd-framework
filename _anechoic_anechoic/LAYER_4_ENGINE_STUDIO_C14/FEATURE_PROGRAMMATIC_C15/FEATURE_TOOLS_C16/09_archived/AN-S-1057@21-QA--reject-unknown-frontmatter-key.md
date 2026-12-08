---
atom_family: SPEC
atom_id: AN-S-1057
container:
  component: C16
tier: 2
context:
  viewpoint: QA
state:
  status: archived
  version: 21
  updated_at: 2026-10-27 19:59:28 +0400
---
## Summary

Reject unknown frontmatter key

# Reject unknown frontmatter key

## Test case

**Fixture:** add one unregistered frontmatter key.

**Expected result:** fail with the stable unknown-frontmatter-key diagnostic **and** a non-zero exit.
