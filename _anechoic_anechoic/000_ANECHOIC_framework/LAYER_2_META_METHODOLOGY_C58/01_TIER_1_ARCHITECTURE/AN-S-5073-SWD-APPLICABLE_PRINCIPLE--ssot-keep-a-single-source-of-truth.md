---
atom_family: SPEC
atom_id: AN-S-5073
concern:
  subject: Single Source of Truth
  path: Project Practice/Project information and context
  relation: is_contained_by
container:
  component: C00
tier: 1
context:
  viewpoint: SWD
  template: applicable_principle
state:
  status: "active"
  version: 2
  updated_at: '2026-12-03T21:36:27+00:00'
relations:
  APPLIES:
  - AN-S-1432
  IS_REPLACEMENT_FOR:
  - AN-S-5073@1

---

**3.2**

## Summary

SSOT — Keep a Single Source of Truth

## Claim

### Prose Claim

Keep one source of truth for each piece of Project information. Make copies from that source instead of editing each copy separately.

## Details

### Examples

A Project maintains a decision in one source and generates a view from it. When the decision changes, a user or tool can refresh the view from that source.
