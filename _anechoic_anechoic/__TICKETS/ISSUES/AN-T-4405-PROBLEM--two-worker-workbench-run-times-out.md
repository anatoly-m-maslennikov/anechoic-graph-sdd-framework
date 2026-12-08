---
atom_family: TKT
atom_id: AN-T-4405
container:
  component: C43
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C43
  path: Project Structure.components
  relation: affects
---

## Summary

Two-worker Workbench run times out

## Claim

### Prose Claim

A second real two-worker run reproduced a five-second timeout in another case; stack and cause analysis were pending.

## Evidence

- @thread:thr_t5h2rw3hbz#msg=3319

## Resolution criteria

Reproduce the exact two-worker test with matching inputs. Capture thread and lease state if it exceeds its budget.
