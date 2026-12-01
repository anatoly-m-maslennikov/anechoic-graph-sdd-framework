---
atom_family: SPEC
atom_id: AN-S-438
container:
  component: C9
tier: 3
context:
  lens: DevOps
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-438@31
state:
  status: "active"
  version: 32
  updated_at: '2026-12-01T17:44:56+00:00'
---
## Summary

Require Portable-Safe Carrier Addresses

## Claim

### Prose Claim


Project-owned Carrier address segments.


**every** Project-owned Carrier address segment

- **must** use **only** portable automation-safe ASCII letters, digits, underscores, hyphens, **and** dots, with `@` admitted in the Archive and Draft identity markers defined by AN-S-5255,
- **must not** contain whitespace, control characters, path separators, shell metacharacters, empty **or** reserved segments, **or** unsafe leading **or** trailing characters,
- **and** **must** remain sibling-unique under ASCII case folding.
