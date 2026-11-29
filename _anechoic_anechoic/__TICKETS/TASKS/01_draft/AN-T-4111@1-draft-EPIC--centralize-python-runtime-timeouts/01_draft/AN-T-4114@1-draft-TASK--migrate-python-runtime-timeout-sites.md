---
atom_family: TKT
atom_id: AN-T-4114
container:
  atom: AN-T-4111
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: "2026-11-29T09:17:33.356723+00:00"
---
## Summary

Migrate Python runtime timeout sites

## Acceptance

Use the AST inventory to find raw timeout arguments, positional timeout
APIs, and custom deadline checks. Convert each non-test site to the
Seed library. Share settings by operational purpose and map all sites to
at most 10 durations, with 5 as the target. Record any changed defaults in
the Seed Solution. Preserve timeout failure behavior.
Replace production timeout switch reads with the mounted settings switch.
Verify finite bounds and the disabled mode through real entry points.
