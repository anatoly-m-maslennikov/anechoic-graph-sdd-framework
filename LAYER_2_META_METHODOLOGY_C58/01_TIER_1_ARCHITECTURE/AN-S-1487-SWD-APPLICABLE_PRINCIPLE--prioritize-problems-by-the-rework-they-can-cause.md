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
  status: "active"
  version: 10
  updated_at: '2026-12-03T21:36:27+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-1487@9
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

Focus early checks and lasting fixes on problems that cause the most downstream rework.

## Details

### Examples

Before a team builds several reports, it checks a data model error that would affect all of them. Fixing the model first avoids rebuilding the reports later.
