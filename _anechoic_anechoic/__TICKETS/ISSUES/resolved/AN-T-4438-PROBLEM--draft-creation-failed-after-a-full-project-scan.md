---
atom_family: TKT
atom_id: AN-T-4438
container:
  component: C35
priority: 2
context:
  template: problem
state:
  status: resolved
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C35
  path: Project Structure.components
  relation: affects
---

## Summary

Draft creation failed after a full Project scan

## Claim

### Prose Claim

Production create_draft spent 303.5 seconds scanning and failed with misleading source_changed; unrelated ingestion errors triggered a fallback, and the test gates had no full-Project lifecycle write.

## Evidence

- @thread:thr_5je2jn33zw#msg=639239
- @thread:thr_5je2jn33zw#msg=639399
- @thread:thr_5je2jn33zw#msg=640211

## Resolution criteria

Historical failure established; subsequent fix and real-Project checks are reported in the same thread, but this audit did not verify current runtime.
