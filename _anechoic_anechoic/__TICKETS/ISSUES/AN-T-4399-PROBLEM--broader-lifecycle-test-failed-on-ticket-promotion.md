---
atom_family: TKT
atom_id: AN-T-4399
container:
  component: C35
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C35
  path: Project Structure.components
  relation: affects
---

## Summary

Broader lifecycle test failed on Ticket promotion

## Claim

### Prose Claim

A broader integration test failed Ticket promotion with Invalid native container after the ontology migration.

## Evidence

- @thread:thr_86zjijbcaj#msg=149063
- @thread:thr_86zjijbcaj#msg=149220

## Resolution criteria

Reported as outside the migration; 50 compiler and 9 worker tests passed. No cause, regression attribution, or subsequent resolution established.
