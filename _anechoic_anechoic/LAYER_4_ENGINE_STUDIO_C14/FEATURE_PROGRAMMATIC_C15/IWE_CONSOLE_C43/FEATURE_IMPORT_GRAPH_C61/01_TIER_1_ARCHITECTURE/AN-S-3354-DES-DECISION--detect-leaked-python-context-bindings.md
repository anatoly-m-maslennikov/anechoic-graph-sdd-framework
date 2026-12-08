---
atom_family: SPEC
atom_id: AN-S-3354
container:
  component: C61
tier: 1
context:
  template: DECISION
  viewpoint: DES
state:
  status: active
  version: 2
  updated_at: '2026-11-26T16:38:46.234356+00:00'
---

## Summary

Detect leaked Python context bindings

## Claim

### Prose Claim

For a recognized temporary ContextVar binding, follow its token across normal
and exceptional exits. Report a missing reset on a witnessed exit and keep
unknown token or context flows unresolved.
