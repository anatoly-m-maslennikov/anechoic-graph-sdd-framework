---
atom_family: TKT
atom_id: AN-T-4446
container:
  component: C50
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C50
  path: Project Structure.components
  relation: affects
---

## Summary

Compiled Model reuse ignored compiler changes

## Claim

### Prose Claim

A cache match could reuse a Model compiled by older code. The fix includes compiler sources in the fingerprint.

## Evidence

- @thread:thr_86zjijbcaj#msg=247950

## Resolution criteria

Change the compiler with unchanged manifests and verify a new Model is compiled.
