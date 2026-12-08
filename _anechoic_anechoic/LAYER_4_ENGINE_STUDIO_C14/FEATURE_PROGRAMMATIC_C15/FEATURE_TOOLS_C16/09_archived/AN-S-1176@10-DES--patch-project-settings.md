---
atom_family: SPEC
atom_id: AN-S-1176
container:
  component: C16
tier: 4
context:
  viewpoint: DES
state:
  status: archived
  version: 10
  updated_at: 2026-10-24 00:28:02 +0400
---
## Summary

Patch project settings

# Patch project settings

the framework **must** provide one deterministic Tool that applies a schema-validated key-level patch **to** project settings, preserves unrelated values, emits the exact effective diff, **and** rejects direct edits **to** values declared as generated.
