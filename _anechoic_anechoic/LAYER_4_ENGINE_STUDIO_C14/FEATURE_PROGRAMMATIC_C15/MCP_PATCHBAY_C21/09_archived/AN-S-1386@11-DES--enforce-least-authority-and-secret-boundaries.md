---
atom_family: SPEC
atom_id: AN-S-1386
container:
  component: C21
tier: 4
context:
  viewpoint: DES
state:
  status: archived
  version: 11
  updated_at: 2026-10-24 00:51:05 +0400
---
## Summary

Enforce least authority and secret boundaries

# Enforce least authority and secret boundaries

MCP **must** grant each projected capability no more authority than its source Tool requires **and** **must** preserve **all** Tool authorization **and** permission checks. Credentials **must** remain bound **to** their admitted transport **and** resource, **and** secrets **must not** appear **in** Tool discovery, model-readable results, diagnostics, logs, progress messages, **or** generated registries.
