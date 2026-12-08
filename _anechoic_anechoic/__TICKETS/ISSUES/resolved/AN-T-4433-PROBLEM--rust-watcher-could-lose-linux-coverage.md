---
atom_family: TKT
atom_id: AN-T-4433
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

Rust watcher could lose Linux coverage

## Claim

### Prose Claim

The watcher could lose coverage after root replacement or queue overflow. Native Linux recovery matched a fresh capture after the correction.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=11687

## Resolution criteria

Exercise root replacement and a burst that overflows the queue, and verify the documented terminal or reconciliation outcome.
