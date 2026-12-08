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
  status: archived
  version: 1
  updated_at: '2026-11-26T16:38:46.211162+00:00'
---

## Summary

Report Python wildcard and private imports

## Claim

### Prose Claim

Use declared exports to check private API use. Report wildcard imports as
uncertain when their symbols cannot be resolved. Preserve documented public
re-exports.
