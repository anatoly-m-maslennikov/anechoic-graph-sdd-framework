---
atom_family: TKT
atom_id: AN-T-4183
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:06:05.574694+00:00'
---
## Summary

Migrate Project tables and views to the AN-T-4179 data roles

## Work

Implement AN-T-4179 under the existing AN-T-3463 data-pipeline Epic by linkage. Map every Current table and view to a target or retirement. Migrate ontology, src, stg, int, mrt, biz, ops and Workbench result data, and preserve required main compatibility views. Inventory scope_units and implementation_objects callers before retirement. Preserve Work Journal durability, saved SQL, Workbench result identities and DuckPGQ registration.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use AN-T-4179 to map Current tables and views and trace compatibility
callers. Compare SQL and schema discovery, stable import occurrences and
Package attribution. Check Workbench result identities and DuckPGQ traversal.

## Definition of Done

- Compare old and new SQL results and schema discovery. Verify full and incremental Atom and Package rows, graph edges, issue routing, stable import occurrences and Package attribution. Verify DuckPGQ registration and traversal.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

## Execution receipt

Released source `15c0bde1eadd0df76d251bae51816dfb15554107`, tree `ac533a15f6997ba63c847b05179e8e048fbd7e52`. AN2 completed C63 Local Release `an-t-4183-role-migration` for version `0.4.4.78` and image `sha256:70471f91a3704e5c385aa45e85937d9849def39e3a31ccf782e5d1b53c73ced2`.

The official receipt is `.anechoic_runtime/simple_local_release/reports/an-t-4183-role-migration.md` in the primary Project. Its SHA-256 is `e8557a4189144b752d0410983d37d5f60fda5b2839163f278388a38e687f197a`. Preflight, Static, Dev E2E Canary and Verify Candidate Canary all record the released source.

On that source, 123 tests and 8 subtests passed. Disposable database fixtures compared old-file migration, saved SQL and Result identity, leased readback, C71 Journal isolation, and full and incremental Atom, Package, graph and issue results.

The disposable two-Project host run passed 17 cases. It recovered Component Structure to `EX-S-7@3` after lost watcher coverage. The unaffected Project reopened with exactly `[reuse]`, and its inventory stayed equal.

Host evidence is `/Users/am/.bb/thread-storage/thr_sakx4pya7n/4183-code-access-host.evidence.json`. Its SHA-256 is `bc0d3c0695c98f6a855f2a6849140a6404672917fbb18f8c3f59ada62fe1d242`. The exact source test log is `/Users/am/.bb/thread-storage/thr_sakx4pya7n/4183-code-access-exact-r2.log`.

The production startup recorded admitted database projection reuse. AN2 observed MCP Ready, Archive complete, zero issues, and SQL readback of 56,328 Atoms, including 50,534 Archived. This production evidence covers reuse and readback. Old-file migration was tested in disposable fixtures.
