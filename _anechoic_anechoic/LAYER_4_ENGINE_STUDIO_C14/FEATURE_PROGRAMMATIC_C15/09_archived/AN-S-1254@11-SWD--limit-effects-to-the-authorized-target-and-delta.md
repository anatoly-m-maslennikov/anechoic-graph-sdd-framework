---
atom_family: SPEC
atom_id: AN-S-1254
container:
  component: C15
tier: 1
context:
  viewpoint: SWD
state:
  status: archived
  version: 11
  updated_at: 2026-11-09 07:45:14 +0400
---

## Summary

Limit effects to the authorized target and delta

## Claim

### Prose Claim

**To** change state, bind the admitted target, explicit delta and required expected state, then apply **only** that authorized change.

## Details

### Scope

New or changed PROGRAMMATIC implementation, including Tools, Apps, MCP adapters and tests.

Candidate source: [CA-M-388@2](archive/CA-M-388-PROGRAMMATIC-CORE--limit-effects-to-the-authorized-target-and-delta@2.md)

- Do not substitute targets, broaden the affected frontier or add semantic operations.
- Observing additional files or state does not grant permission to change them.
- An unresolved, ambiguous, stale or unsupported binding stops the affected change; it does not authorize a fallback target or broader effect.

Source basis: CA-M-376, CA-M-381.
