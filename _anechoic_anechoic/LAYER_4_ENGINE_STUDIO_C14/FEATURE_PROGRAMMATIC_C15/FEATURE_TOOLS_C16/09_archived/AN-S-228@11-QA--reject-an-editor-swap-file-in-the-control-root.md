---
atom_family: SPEC
atom_id: AN-S-228
container:
  component: C16
tier: 4
context:
  viewpoint: QA
state:
  status: archived
  version: 11
  updated_at: 2026-10-23 03:17:34 +0400
---
## Summary

Reject an editor swap file in the control root

# Reject an editor swap file in the control root

## Test case

**Fixture:** add one editor swap file under the control root.

**Expected result:** fail with the stable non-governed-control-root-file diagnostic **and** a non-zero exit.
