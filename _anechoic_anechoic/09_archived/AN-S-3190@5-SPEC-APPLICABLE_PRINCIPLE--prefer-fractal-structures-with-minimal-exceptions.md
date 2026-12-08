---
atom_family: SPEC
atom_id: AN-S-3190
concern:
  subject: Fractal structure consistency
  path: Design Foundations/Information and complexity
  relation: is_contained_by
container:
  component: C00
tier: 1
context:
  viewpoint: SPEC
  template: applicable_principle
relations:
  APPLIES:
  - AN-S-1432
state:
  status: "archived"
  version: 5
  updated_at: "2026-11-27T13:06:15.103814+00:00"
---

**P34**

## Summary

Prefer fractal structures with minimal exceptions

## Claim

### Prose Claim

When you organize a structure, try to use the same rules at each level,
with minimal exceptions.

## Details

This is a Project Applicable Principle. Its parent Axiom is AN-S-1432,
“Clear structure and ownership make information easier to maintain.”

### Examples

A Component and its nested Component each declare their own contract using the same structure.
