---
atom_family: TKT
atom_id: AN-T-4430
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C14
  path: Project Structure.components
  relation: affects
---

## Summary

A 64 MiB transport ceiling stopped full Model generation

## Claim

### Prose Claim

Full generation exceeded the 64 MiB limit. Raising the limit allowed the full rebuild to complete on a fresh disk index. This evidence closes the observed 64 MiB incident only.

## Evidence

- @thread:thr_86zjijbcaj#msg=135655
- @thread:thr_86zjijbcaj#msg=136308
- @thread:thr_86zjijbcaj#msg=137850

## Resolution criteria

The captured full Project rebuild passes through the normal entry point within the configured transport envelope.
