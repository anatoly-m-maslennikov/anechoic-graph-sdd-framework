---
atom_family: SPEC
atom_id: AN-S-1485
concern:
  subject: Bounded work scopes
  path: Design Foundations/Information and complexity
  relation: is_contained_by
container:
  component: C00
tier: 1
context:
  viewpoint: SWD
  template: applicable_principle
state:
  status: "archived"
  version: 6
  updated_at: "2026-11-27T13:06:14.898797+00:00"
relations:
  APPLIES:
  - AN-S-1484
  SERVES:
  - AN-S-1233
---

**P21**

## Summary

Break work into scopes small enough to reason about

## Claim

### Prose Claim

Give each task a clear boundary and keep its dependencies easy to find. That lets people and agents work on one part without losing how it fits into the whole.

## Details

### Examples

A team separates a data import change from a report layout change and records their shared data format. Each task has a clear boundary, and its dependency remains easy to find.
