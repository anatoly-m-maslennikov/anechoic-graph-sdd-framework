---
atom_family: TKT
atom_id: AN-T-4334
container:
  atom: AN-T-4321
priority: 2
context:
  template: analysis_report
state:
  status: draft
  version: 1
  updated_at: '2026-12-08T12:24:31.433054+00:00'
---

## Summary

Verify the static failure path pilots

## Scope

The static pilot models declared Python entry points. It reports missing
explicit errors, automatic retries, and custom rollback. Native database
transaction abort is an allowed safeguard.

## Evidence

- Injecting an Atom revision source-recheck failure removed the generated
  archive. The caller received one source-changed error. A real isolated
  DuckDB transaction discarded its uncommitted write on rollback.
- C69 returned `None` for an incompatible checkpoint and for an injected
  capture failure. The first case made no capture call. The second made
  one capture call. On the extracted caller path, the formal checker
  accepted expected absence and flagged the swallowed failure.
- The discovery scan retained all ten reviewed warnings.
- The configured formal entry has unresolved Python constructs. Whole
  C201 runtime conformance and Lean binding remain open.
