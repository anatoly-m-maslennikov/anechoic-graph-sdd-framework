---
atom_family: SPEC
atom_id: AN-S-1167
container:
  component: C16
tier: 1
context:
  viewpoint: DES
state:
  status: archived
  version: 16
  updated_at: 2026-10-25 17:32:27 +0400
---
## Summary

Validate generated-data stage pipelines

# Validate generated-data stage pipelines

the framework **must** provide a deterministic Tool that validates the registered `src → stg → mrt → biz` prefixes, forward-only dependencies, declared source frontiers, **and** the separation of generated outputs from semantic authority.
