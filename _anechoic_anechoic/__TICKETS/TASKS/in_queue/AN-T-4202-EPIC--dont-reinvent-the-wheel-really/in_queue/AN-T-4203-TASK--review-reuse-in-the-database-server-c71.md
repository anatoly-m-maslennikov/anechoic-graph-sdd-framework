---
atom_family: TKT
atom_id: AN-T-4203
container:
  atom: AN-T-4202
priority: 2
context:
  template: task
  label: Task
state:
  status: in_queue
  version: 1
  updated_at: '2026-12-01T21:56:02.906336+00:00'
---
## Summary

Review reuse in the Database Server C71

## Work

Check upstream DuckDB 2.0 Quack with the pinned Rust `duckdb` crate. Identify which custom SQL transport code it could remove. Compare a thin `quack_protocol` client if a client without embedded DuckDB is needed. Keep Arrow Flight SQL and PostgreSQL-wire servers as alternatives for a demonstrated interoperability need.

Use a disposable Project database to check DuckPGQ, query visibility during refresh, and C71's Project binding, read-only limits, paging, and export. Record the candidate, evidence, and proposed C71 Spec change.

## Done when

AN-S-5255 records the decision, the code that reuse could remove, the evidence, and the proposed Component Spec change. Give a concrete reason if keeping the current implementation is the better fit.
