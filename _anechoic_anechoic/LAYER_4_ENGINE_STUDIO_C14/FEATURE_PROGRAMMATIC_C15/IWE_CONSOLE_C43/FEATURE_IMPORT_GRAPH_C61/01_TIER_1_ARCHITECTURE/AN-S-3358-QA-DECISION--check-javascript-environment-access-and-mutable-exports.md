---
atom_family: SPEC
atom_id: AN-S-3358
container:
  component: C61
tier: 1
context:
  template: DECISION
  viewpoint: QA
state:
  status: active
  version: 4
  updated_at: '2026-12-03T21:41:55+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3358@3
---

## Summary

Check JavaScript environment access and mutable exports

## Claim

### Prose Claim

Check supported process.env effects against ENV grants. Follow known aliases
of exported mutable objects to the owner. Retain unresolved findings when the check cannot resolve the alias.
