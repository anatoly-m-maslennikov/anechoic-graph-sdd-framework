---
atom_family: SPEC
atom_id: AN-S-5183
container:
  component: C14
tier: 1
context:
  viewpoint: SWD/SWCS
state:
  status: active
  version: 3
  updated_at: '2026-12-03T21:36:27+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5183@2
---

## Summary

Limit Engine source comments to consumed directives

## Claim

Engine source and tests must contain no prose comments. Keep only comments that an interpreter, build tool, or static analyzer uses. These include shebangs, encoding declarations, type annotations, and applicable lint suppressions.

An explicit purge must preserve code behavior, string literals, docstrings and required directives.
