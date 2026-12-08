---
atom_family: SPEC
atom_id: AN-S-1386
container:
  component: C21
tier: 1
context:
  viewpoint: DES
state:
  status: archived
  version: 19
  updated_at: 2026-10-27 19:59:50 +0400
---
## Summary

Enforce least authority and secret boundaries

# Enforce least authority and secret boundaries

MCP **must** grant each projected capability no more authority than its source Tool requires **and** **must** preserve **all** Tool authorization **and** permission checks. Credentials **must** remain bound **to** their admitted transport **and** resource, **and** secrets **must not** appear **in** Tool discovery, model-readable results, diagnostics, logs, progress messages, **or** generated registries.
