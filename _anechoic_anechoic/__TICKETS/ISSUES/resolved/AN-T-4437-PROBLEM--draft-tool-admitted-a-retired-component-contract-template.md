---
atom_family: TKT
atom_id: AN-T-4437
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

Draft tool admitted a retired Component Contract template

## Claim

### Prose Claim

A hardcoded handler accepted explicit create_draft requests for standalone Component Contracts after the Model retired the template. The retirement work blocked new writes and replaced the old lifecycle smoke fixture.

## Evidence

- @thread:thr_86zjijbcaj#msg=228654
- @thread:thr_86zjijbcaj#msg=228717
- @thread:thr_86zjijbcaj#msg=228992

## Resolution criteria

Reject new or promoted standalone Component Contracts while retaining reads of historical revisions.
