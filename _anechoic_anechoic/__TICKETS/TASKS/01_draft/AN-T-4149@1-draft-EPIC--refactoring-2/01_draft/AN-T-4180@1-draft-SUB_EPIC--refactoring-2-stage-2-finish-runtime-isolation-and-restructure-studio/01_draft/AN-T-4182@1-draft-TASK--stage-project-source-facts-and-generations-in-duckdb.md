---
atom_family: TKT
atom_id: AN-T-4182
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T09:36:20.209556+00:00'
---
## Summary

Stage Project source facts and generations in DuckDB

## Work

Load Atom and Realization Graph source facts through RW in bounded batches. Store carrier paths and hashes, parsed rows and capture issues. Publish each completed staging scope and its generation and coverage together. Replace returned snapshots and the Beta Spec snapshot round trip with Project-scoped SQL reads.

Source Loaders can read their declared capture scope directly and
open disposable private DuckDB files for staging. Publish Project
rows only through RW.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Compare full and incremental source inventory, parsed rows and diagnostics
through Project-scoped SQL. Trace offline and watcher changes through RW to
staging, generation and coverage. Record foreground Ready and Archive
completion separately.

## Definition of Done

- Verify the same source inventory, parsed data and diagnostics on full and incremental loads. Report foreground Ready and Archive completion separately. Verify offline changes and watcher add, edit, rename, move and delete.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

## Release evidence

C63 Local Release `an-t-4182-source-staging` completed on source
`18091397949e8fc55900518b7cacc44461fd919c` and delivered version
`0.4.4.78`. Image
`sha256:bbe40e7665f2f4c571cb7404dbd62b3e3baa0f791bb7f76afee3ef9d866ecdab`
is healthy on port 7777. The release receipt is
`.anechoic_runtime/simple_local_release/reports/an-t-4182-source-staging.md`
with SHA-256 `bf7727f50c59734aced902c8d69c36284a3b9c57c4220fad09d2025cf1e5ea37`.

Preflight, Static, Dev E2E and packaged smoke passed. Packaged smoke
reused the Dev E2E database and confirmed the Rust Atom Loader.

MCP reported Ready after 543.773 seconds of runtime startup. Delivery
also verified Archive completion. Live SQL returned 56,315 Atoms,
including 50,534 Archived, with zero ingestion issues.

The mounted live Project still uses older governing revisions.
Reconciliation of those revisions requires separate approval.
