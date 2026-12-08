---
atom_family: SPEC
atom_id: AN-S-3352
container:
  component: C61
tier: 1
context:
  template: DECISION
  viewpoint: DES
state:
  status: active
  version: 2
  updated_at: '2026-12-03T21:41:55+00:00'
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-3352@1
---

## Summary

Report Python wildcard and private imports

## Claim

### Prose Claim

Use declared exports to check private API use. Report wildcard imports as
uncertain when the check cannot resolve their symbols. Preserve documented public
re-exports.
