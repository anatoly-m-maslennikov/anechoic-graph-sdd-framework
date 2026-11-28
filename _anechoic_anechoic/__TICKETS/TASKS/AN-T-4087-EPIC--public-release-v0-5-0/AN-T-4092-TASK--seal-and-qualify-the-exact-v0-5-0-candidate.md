---
atom_family: TKT
atom_id: AN-T-4092
container:
  atom: AN-T-4087
priority: 2
context:
  template: task
  label: Task
relations:
  IS_BLOCKED_BY:
  - AN-T-4088
state:
  status: in_queue
  version: 1
  updated_at: '2026-11-28T08:08:02+00:00'
---
## Summary

Seal and qualify the exact v0.5.0 candidate

## Work

Seal the agreed amm/dev source in a clean disposable checkout with
version.toml set to 0.5.0. Record the immutable source SHA, public base
SHA, Model and Manifest pins, and built image ID.

## Acceptance

Use the supported Release commands and the full suite. Record passing
Static, required host Functional, packaged image tests, the real MCP
canary, and installed runtime verification. Bind the receipts to the
same source and image.

If a fix changes the candidate, verify the new inputs through the
supported release continuation.
