---
atom_family: TKT
atom_id: AN-T-4213
container:
  atom: AN-T-4209
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-02T09:25:11.207686+00:00'
---

## Summary

Run the fix-or-rewrite pilot on C71

## Work

Use the Database Server beta (C71) implementation, its current Spec, and the target SQL boundary from Refactoring 2 Stage 2. Reuse the evidence from the C71 reuse review. Produce the compact code map, measured baseline, behavior delta, fix and rewrite estimates, and a recommendation with unresolved items. Keep the pilot read-only.

## Pilot result

Use the passive SQL boundary from AN-T-4148 and AN-T-4181 as the target.
The Kernel owns the Project DuckDB database. It receives RO and RW
requests, validates Project binding and write grants, executes SQL and
transactions, and returns rows, receipts, or errors. The target has
zero imports from other Studio Components and zero outbound Runtime
calls. Clients reach the Kernel through the existing RO and RW contract.

Source loaders, Model and Structure compilation, publication sequencing,
and Workspace and result delivery policies belong to their respective
owners. Treat these as transfers. Count their behavior at the new owner.
Kernel parity covers SQL and transaction semantics, Project isolation,
and compatibility with the database the Kernel opens.

### Measured release baseline

The Realization Graph scan used qualified source `504bc36d7e50b3f2abd9f498a9b15fe08dff9cf9` from the
`an-t-4185-locked-registry` receipt.
Graph SHA-256 `4b6b7c170a8dd434c7bd5d4c0a9cbaf0c2fb9070744f0e5b7500000593288e71`.

| Metric | Measured |
| --- | ---: |
| C71 implementation modules | 54 |
| C71 implementation bytes | 380658 |
| C71 Code Units | 476 |
| Resolved incoming call sites | 96 |
| Imports reaching other Project paths | 16 |
| Imports reaching external dependencies or the standard library | 210 |
| Resolved outgoing Code Unit call sites | 1 |

The baseline still imports Model and Structure host code and Project
Adapters. The measured import and call counts cover the current tree.
Incoming calls and resolved Code Unit calls are separate from outbound
Runtime calls. The binding still points to Archived `AN-S-3335@30`.

### Decision

The earlier estimates used the whole transitional C71 tree. Withdraw
them. Compare two implementations of the same passive contract.
The fix plan keeps only the existing code that serves the contract.
The rewrite plan implements that same contract in Rust. Both must pass
the same frozen RO, RW, error, rollback, and database reopen cases.

### Measured passive SQL slice

Measure the two generic C59 SQL route modules and the named source spans
they can reuse for SQL admission, Project binding, connection leases,
socket validation, and DuckDB access restrictions. Use the same qualified
release source. Count physical lines and UTF-8 bytes. The slice spans
11 files and contains 24 functions and classes.

| Retained server work | Lines | Bytes |
| --- | ---: | ---: |
| SQL route handlers | 172 | 5721 |
| Read admission and error types | 46 | 1517 |
| Database connection and Project binding | 90 | 3088 |
| Connection leases and socket validation | 33 | 1205 |
| DuckDB access restrictions | 4 | 264 |
| **Total** | **345** | **11795** |

Ten focused tests passed in 6.75 seconds. They exercised
the generic write handler, the RO and RW client contract, the read-only
catalog, and persistent Project binding and rollback.

The measured slice is reusable source for a standalone server.
Estimate the new process wiring and lifecycle separately.
The fix-or-rewrite verdict stays open until the two plans account for
that work and preserve the same contract. AN-T-4190 tracks Rust parity.

### Release baseline code map

```text
./: create_app, database_route, open_database, create_app.sync_sources, database_route.database, …
analysis_sql/query/: connect, main_objects, result_ttl, QueryHistory, QueryHistory.append, …
realization_support/model/: apply_spec_delta, managed, model_tree_rows, prepare, primary_entity_properties, …
storage/: open_bound_database, database_path
storage/checkpoint/: _replace_checkpoint, checkpoint_changes_pending, fold_checkpoint, initialize_checkpoint, read_checkpoint, …
analysis_sql/: projection_sql__shared.py
analysis_sql/results/: ProjectGraphPending, QueryResults, QueryResults.drop, QueryResults.page, QueryResults.prune, …
realization_support/: StaleSpec, initialize, prepare_dependency_review, reader, reader.read, …
realization_support/archive_generation/: admit_archive, archive_pending, archive_route, archive_route.admit, backfill_archive_versions, …
realization_support/delta/: DeltaReconciliationRequired, _IngestionIssue.nonempty, apply_native_delta, apply_native_delta_in_transaction, archive_path, …
realization_support/native/: DuplicateNativeAtom, NativeAtom, NativeRelation, native_edges, replace_native_atoms, …
result_computation/: grid_page, group_key, parse_grid, result_value
server_runtime/: _HttpFormatter.format, _artifact_route.artifact, _health_route.health, _open_sources.mount, _rebuild_route.rebuild, …
storage/generation/: BatchArtifact, GenerationBaseChanged, ModelColumnsChanged, _ReuseInputs.validate_digest, compiler_refresh_route, …
storage/journal/: initialize_file_journal, initialize_journal, journal_database_path, sync_file_journal, sync_journal, …
storage/saved_queries/: SavedQueryJournal, SavedQueryJournal.invoke, SavedQueryJournal.save, _SavedQueryRecord.as_event, list_saved_queries, …
storage/workspace/: WorkspaceStore, WorkspaceStore.invoke, _View.validate_text, _Workspace.validate_binding, _Workspace.validate_id
```
