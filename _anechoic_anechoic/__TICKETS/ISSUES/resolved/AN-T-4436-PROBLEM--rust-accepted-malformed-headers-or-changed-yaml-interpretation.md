---
atom_family: TKT
atom_id: AN-T-4436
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

Rust accepted malformed headers or changed YAML interpretation

## Claim

### Prose Claim

The Rust parser disagreed with the Python baseline for reported malformed inputs and YAML values. Corrected parser tests passed and 55,267 normal corpus rows matched.

## Evidence

- @thread:thr_ubfg8ww4bq#msg=11687

## Resolution criteria

Rerun the specific malformed and typed YAML fixtures against both parsers.
