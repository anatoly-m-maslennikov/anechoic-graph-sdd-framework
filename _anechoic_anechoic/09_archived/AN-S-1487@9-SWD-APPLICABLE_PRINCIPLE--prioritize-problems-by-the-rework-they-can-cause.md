---
atom_family: SPEC
atom_id: AN-S-1487
concern:
  subject: Rework risk prioritization
  path: Project Practice/Verification and rework
  relation: is_contained_by
container:
  component: C00
tier: 1
context:
  viewpoint: SWD
  template: applicable_principle
state:
  status: archived
  version: 9
  updated_at: '2026-11-27T17:49:09.957980+00:00'
relations:
  APPLIES:
  - AN-S-1434
  SERVES:
  - AN-S-3037
---

**6.2**

## Summary

Prioritize problems by the rework they can cause

## Claim

### Prose Claim

Put the most effort into early checks and lasting fixes where a problem would force the most downstream work to be redone.

## Details

### Examples

Before a team builds several reports, it checks a data model error that would affect all of them. Fixing the model first avoids rebuilding the reports later.
