---
atom_family: TKT
atom_id: AN-T-4435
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

Rust staging treated symlinks inconsistently

## Claim

### Prose Claim

The Rust review found inconsistent symlink handling on the staged path. The reported correction passed the native source checks.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=11687

## Resolution criteria

Exercise the reported symlink fixture and verify capture and watcher use the same policy.
