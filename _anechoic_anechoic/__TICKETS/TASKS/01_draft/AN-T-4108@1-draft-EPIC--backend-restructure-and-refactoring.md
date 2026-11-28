---
atom_family: TKT
atom_id: AN-T-4108
container:
  component: C14
priority: 2
context:
  template: task
  label: Epic
state:
  status: draft
  version: 1
  updated_at: "2026-11-28T22:03:07Z"
---

## Summary

Backend restructure and refactoring

## Objective

Separate Studio runtimes by responsibility. Connect them through
versioned call interfaces and enforce zero imports between runtime
implementations. Keep the DB Server as the owner of the live DuckDB.

## Work

1. Review Spec Proposal AN-T-4109 and agree on the runtime contracts.
2. Define the DB Server interfaces for queries, bounded batches and
   transactional publication.
3. Separate source capture, Canon building, orchestration, lifecycle
   tools, formal verification and the API Gateway through those interfaces.
4. Route IWE Web and MCP through the Gateway. Preserve public query and
   lifecycle behavior through the transition.
5. Add independent runtime builds, import boundary checks and
   cross-process integration checks.

## Acceptance

Each runtime builds independently. Contract tests exercise the actual
process boundaries. A failed publication leaves the previous generation
queryable. A successful publication makes the generation and its
checkpoint visible together.

Verify cold startup, watcher-triggered refresh, a lifecycle write and
queries from both client interfaces on the same Project. Record
foreground Ready and Archive completion separately.

## Related work

AN-T-4107 covers the existing Studio Atom capture handoff. AN-T-4101
covers the Realization Graph hot path. AN-T-4100 covers Rust to Lean.
