---
atom_family: SPEC
atom_id: AN-S-175
container:
  component: C16
tier: 4
context:
  viewpoint: DES
state:
  status: archived
  version: 12
  updated_at: 2026-10-24 01:28:26 +0400
---
## Summary

Validate an artifact catalog

# Validate an artifact catalog

the framework **must** provide one deterministic read-only Tool that compares a registered artifact catalog with its declared authoritative source frontier **and** fails closed on missing, stale, duplicate, unknown, **or** inconsistent entries.
