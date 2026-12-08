---
atom_family: TKT
atom_id: AN-T-4432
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

Rust loader admitted conflicting control-root evidence

## Claim

### Prose Claim

The initial Rust review found control-root ambiguity. The later candidate applied the guard and passed the native fixture checks.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=11687

## Resolution criteria

Present conflicting control-root evidence and require explicit refusal.
