---
atom_family: SPEC
atom_id: AN-S-5193
container:
  component: C71
tier: 1
context:
  viewpoint: SWD/INTERNAL_API/IPC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5193@2
state:
  status: draft
  version: 3
  updated_at: '2026-12-02T09:17:40.438257+00:00'
---

## Summary

Serve Database Server SQL requests and results

## Claim

Serve one read-only SELECT
per request with no external access and at most 1,000 rows.

Return cached rows inline or disposable Project files. Export full Run
or requested Page or View Fetch as JSON matrix, CSV, or TOON, preserving
positions and column names. On export failure return partial with the
query ID and retain the result. Apply Run preview before materialization
and retain it at refresh. Apply Page and Fetch previews only to delivery.

## Details

### Quack Database Server Beta candidate

Under AN-T-4203, evaluate an upstream DuckDB 2.0 Quack server and the
pinned Rust `duckdb` client. A candidate that moves Project database
ownership to the server is a separate Beta Component alongside C71.
Select it explicitly. Give it a separate endpoint and a disposable
Project database. The selected server alone opens its writable file.

Keep Quack on the trusted side of the Project boundary. Reserve Project
binding, admitted generation, read-only limits, retained results and
exports for the Project-facing API. Compare a representative DuckPGQ
query, refresh visibility, failure recovery and delivery behavior on
equivalent Project fixtures before proposing cutover.
