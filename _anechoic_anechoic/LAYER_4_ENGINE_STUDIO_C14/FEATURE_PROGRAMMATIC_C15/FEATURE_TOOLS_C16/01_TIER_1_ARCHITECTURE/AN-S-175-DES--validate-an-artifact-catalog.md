---
atom_family: SPEC
atom_id: AN-S-175
concern:
  subject: "Projection"
  path: "Model/Graph/Node//Artifact//Derived"
  relation: "is_narrower_than"
container:
  component: C16
tier: 1
context:
  viewpoint: DES
state:
  status: active
  version: 19
  updated_at: "2026-11-27T16:16:01.404965+00:00"
---
## Summary

Validate an artifact catalog

# Validate an artifact catalog

the framework **must** provide one deterministic read-only Tool that compares a registered artifact catalog with its declared authoritative source frontier **and** fails closed on missing, stale, duplicate, unknown, **or** inconsistent entries.
