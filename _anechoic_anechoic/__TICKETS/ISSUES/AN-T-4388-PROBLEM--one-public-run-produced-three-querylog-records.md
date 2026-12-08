---
atom_family: TKT
atom_id: AN-T-4388
container:
  component: C14
priority: 2
context:
  template: problem
state:
  status: active
  version: 1
  updated_at: '2026-12-08T13:59:15.824756+00:00'
concern:
- subject: C14
  path: Project Structure.components
  relation: affects
---

## Summary

One public Run produced three QueryLog records

## Claim

### Prose Claim

The pinned e292617c public Run produced three QueryLog entries. This proves duplicated records for the observed Run. It does not establish three query executions. The audit did not confirm whether the current branch still duplicates entries.

## Evidence

- @thread:thr_s7mk2nxt95#msg=18170 `rust-inventory/issue-migration/e29261-public-querylog-cardinality.json`

## Resolution criteria

Run one public request on the admitted current route and verify exactly one corresponding QueryLog record.
