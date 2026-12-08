---
atom_family: TKT
atom_id: AN-T-4427
container:
  component: C116
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C116
  path: Project Structure.components
  relation: affects
---

## Summary

Public Run returns NDJSON to a JSON caller

## Claim

### Prose Claim

The public caller expects one JSON Run object, but C116 emits NDJSON, so the caller fails before Page on the pinned commit.

## Evidence

- @thread:thr_s7mk2nxt95#msg=8458
- @thread:thr_s7mk2nxt95#msg=8686

## Resolution criteria

Pinned 4ea2dcf3 selected streaming for every Run, breaking caller before Page. Subsequent C117 verification on f7ef3a12 returned JSON Result ID and passed Page and invalid SQL controls.
