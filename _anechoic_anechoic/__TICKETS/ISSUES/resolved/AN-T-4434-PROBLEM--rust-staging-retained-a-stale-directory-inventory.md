---
atom_family: TKT
atom_id: AN-T-4434
container:
  component: C30
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C30
  path: Project Structure.components
  relation: affects
---

## Summary

Rust staging retained a stale directory inventory

## Claim

### Prose Claim

Review reproduced stale directory rows before the staging fixes. The corrected native checks and full corpus comparison passed.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=11687

## Resolution criteria

Replace or remove the affected directory and compare watcher output with a fresh capture.
