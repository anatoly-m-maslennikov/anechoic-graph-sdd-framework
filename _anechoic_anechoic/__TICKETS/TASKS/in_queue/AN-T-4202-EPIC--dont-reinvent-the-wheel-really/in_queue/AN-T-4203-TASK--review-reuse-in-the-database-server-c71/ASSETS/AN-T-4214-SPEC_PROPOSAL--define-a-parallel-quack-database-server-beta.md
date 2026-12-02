---
atom_family: TKT
atom_id: AN-T-4214
container:
  atom: AN-T-4203
priority: 2
context:
  template: spec_proposal
state:
  status: active
  version: 1
  updated_at: '2026-12-02T09:22:44.876432+00:00'
---
## Summary

Define a parallel Quack Database Server Beta

## Proposed Spec

### Component and selection

Declare a new Database Server Quack Beta Component under C67, alongside
C71. Use a fresh Component ID and a unique SPEC Atom ID. C116 is a
candidate Component ID. Confirm both allocations at declaration time.

Select the Beta explicitly. Keep C71 as the default and available for
comparison and rollback. Give each selected Project an independent
endpoint and database path. Use equivalent disposable Project copies
when running C71 and Beta side by side. One server process owns each
writable file.

### Reuse and authority

Reuse the DuckDB 2.0 Quack server and the existing Rust `duckdb` client.
Use Quack as an internal protocol. The Project-facing boundary enforces
Project binding, admitted-generation visibility, read-only query limits,
and retained result and export behavior from AN-S-5193.

Keep DuckPGQ in the database execution path. Verify the installed
extension and query behavior on the packaged platforms. Test restart and
rollback without giving two processes write access to the same file.

### Compare before cutover

Use the same Project fixtures for both Components. Compare a DuckPGQ
query, refresh visibility, rejection of writes and external access,
pagination, export, and failure recovery. Verify two-Project isolation
and the ability to select C71 again. Record the code that Quack replaces
and the compatibility evidence under AN-T-4203.

AN-T-4202 applies the parallel Beta rule in the AN-S-5255 Spec Draft.
AN-T-2976 provides the prior parallel Component precedent.
