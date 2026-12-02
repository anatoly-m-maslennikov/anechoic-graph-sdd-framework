---
atom_family: TKT
atom_id: AN-T-4181
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T14:45:09.711888+00:00'
---
## Summary

Isolate the passive DB Server and the L0 SQL libraries

## Work

Keep DuckDB ownership and SQL execution in the Kernel. Consolidate existing read clients on AN-T-4173's Programmatic L0 RO library and add the RW library for authorized SQL writes and transactions. RO imports no Programmatic Component. RW may import only RO. Move Kernel-owned source rebuilds, lifecycle dispatch and publication policy to their declared owners.

Apply the storage boundaries in AN-T-4148. Only the DB Server's
Database File Adapter opens the live Project database. Use File
Reader, File Writer, Directory Reader, and Directory Writer for
Project filesystem operations outside the declared Source Loader
capture paths.
Record the owners and permitted consumers in the Component Manifests.
Add the report-only Static check for filesystem and database imports
outside the approved owners. Reuse Realization Graph capture.
Apply separate `RUNTIME_SCRATCH` and `PROJECT_MOUNT` channel grants.
Verify that scratch access stays in the owner's assigned root.
Verify that missing or mismatched Project, operation, or path grants
leave no file effects, including Project staging paths and locks.
Cover links out of scope and a copy or move whose source or
destination fails the grant check.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Check the passive DB Server and RO/RW import and process boundaries under
AN-T-4148. Use routed controls for Project selection, read-only enforcement
and rollback. Check file effects under the separate scratch and mount grants,
including a denied endpoint of a copy or move.

## Definition of Done

- Verify separate processes, read-only enforcement, Project selection, batch writes and rollback. Test that the Kernel runs with neither source capture nor the Orchestrator imported.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

## Release evidence

C63 Local Release `an-t-4181-passive-db-r2` completed on source `ed983cf2bd715f46d44ebe2cf390713968371cf8`. Image `sha256:28b6d26a7dc08e47e61321cdc7de002696630af7827853cda3b55d0d100e684a` is healthy on port 7777. Preflight, Static, Dev E2E and packaged smoke passed. The packaged smoke reused the Dev E2E database. Live MCP and SQL returned 56,299 Atoms, including 50,519 Archived, with zero ingestion issues. The release receipt is `.anechoic_runtime/simple_local_release/reports/an-t-4181-passive-db-r2.md`.
