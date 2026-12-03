---
atom_family: TKT
atom_id: AN-T-4200
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T15:04:28.878791+00:00'
---
## Summary

Deliver Atom changes through the shared Rust watcher

## Work

Follow the AN-T-4180 Task order. After AN-T-4182, adapt the existing Rust notify watcher to emit Project-relative source changes. Use one watcher Runtime implementation for both loaders, hosted through the existing C45 lifecycle. Keep separate watch registrations and event scopes per Project.

Use the existing C45 dispatch to call the Rust Atom loader. Preserve the loader contract from capture through RW and Project staging. The watcher reports source changes and coverage gaps. It holds no DB write grant.

Use the existing C45 and Current Kernel path for watcher delivery and public queries. Keep DB Kernel Beta isolated: no cross-Component imports, calls, grants or selection. Keep watcher delivery, coverage recovery and client integration in this Task.

Reuse existing event filtering and mount behavior. Preserve rename pairs, directory moves, batching and missed-event recovery.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Trace the Rust watcher through C45, the Atom loader and Current C59 on
host and in packaged Studio. Use the two-Project controls for coverage
recovery and two authorized clients reading during staging, failed
publication and recovery.

## Definition of Done

- Verify watched add, edit, rename, move and delete through Atom staging in two mounted Projects. Verify restart reconciliation, excluded paths, and no cross-Project effects.
- Verify two authorized public clients can read the last admitted Project generation while Archive or loader work is prepared and during failed publication and recovery. Verify serialized writes, Project isolation, retained results, paging and Graph behavior under their governing contracts.
- Verify the Rust watcher is the event source in the host and packaged Studio paths.
- Record the exact source and successful C63 Local Release receipt.

## Release evidence

AN2 completed C63 Local Release `an-t-4200-concurrent-current` on
source `2d4be6434cd9b9c420751f8a3c7b780f78d47ea7` and installed version `0.4.4.78`.
The installed image is
`sha256:b1c56f1e72e46b63427bcfdcbf56a57c6e0d9fa6975ce2c516c33ee4fd304aa3`.
The primary Project receipt is `.anechoic_runtime/simple_local_release/reports/an-t-4200-concurrent-current.md`
with SHA-256 `973b9afa10f962c7c79bdb1748a03675b8565dc5ba5509e0527e80aae4bfd2aa`.

Preflight, 72 Static tests, 123 Dev E2E tests, and the packaged candidate
canary passed. Packaged verification confirmed Rust watcher poll mode and
database reuse.

The installed Runtime reached Ready in 437.681 seconds. The delivery
check found 56,328 Atoms, including 50,534 Archived, and zero ingestion
issues.

Separate host verification used two public REST and MCP clients in disk
and memory modes. It verified overlap with a paused writer, rollback,
and atomic refresh of Results from late Runs. Packaged verification did
not independently repeat that concurrency schedule. The mounted Project's
governing revisions were unchanged.
