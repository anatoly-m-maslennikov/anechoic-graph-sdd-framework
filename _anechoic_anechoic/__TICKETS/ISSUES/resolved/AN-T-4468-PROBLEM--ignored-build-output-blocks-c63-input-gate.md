---
atom_family: TKT
atom_id: AN-T-4468
container:
  component: C63
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C63
  path: Project Structure.components
  relation: affects
---

## Summary

Ignored build output blocks C63 input gate

## Claim

### Prose Claim

C63 stopped before effects because ignored atom_ingest/target was scanned as an unallowed gate input; clean Git status did not reveal it and recovery moved 454 MiB intact.

## Evidence

- @thread:thr_zkwn7cnxae#msg=5064

## Resolution criteria

Run Local Release with an ignored Rust target directory and verify the gate identifies the declared artifact policy explicitly.
