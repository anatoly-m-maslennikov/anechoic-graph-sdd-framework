---
atom_family: SPEC
atom_id: AN-S-1250
container:
  component: C23
tier: 4
context:
  viewpoint: DES
state:
  status: archived
  version: 6
  updated_at: 2026-10-24 01:33:47 +0400
---
## Summary

Persist bounded session-engine state

# Persist bounded session-engine state

the framework **must** persist the minimum project-local session state required **to** resume routing **after** context compaction under `.anechoic_runtime`.
