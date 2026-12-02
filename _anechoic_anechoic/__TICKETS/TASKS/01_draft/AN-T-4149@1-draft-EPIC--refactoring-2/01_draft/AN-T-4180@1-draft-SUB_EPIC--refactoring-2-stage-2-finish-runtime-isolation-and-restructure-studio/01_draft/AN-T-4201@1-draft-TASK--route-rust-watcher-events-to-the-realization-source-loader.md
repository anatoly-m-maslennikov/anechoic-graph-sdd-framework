---
atom_family: TKT
atom_id: AN-T-4201
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T15:04:28.954707+00:00'
---
## Summary

Route Rust watcher events to the Realization source loader

## Work

Use the same watcher introduced by AN-T-4200. Add the Realization scope to the existing C45 dispatch. Call the current Python Realization source loader and keep its staged facts and RW contract. Reuse the existing Rust capture helpers that the Python loader calls.

Route a batch to each applicable loader once. Preserve code changes, rename and move pairs, trace updates, and relevant Component and binding changes. Coalesce repeated events without losing source coverage. Use AN-T-4183 through AN-T-4185 for downstream publication and derived database work.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Trace Atom-only, Realization-only and mixed batches through the shared
Rust watcher and C45 to each applicable loader on host and in packaged
Studio. Check stage coverage after restart and missed events, and isolation
between the two Projects.

## Definition of Done

- On host and in the packaged runtime, show both loaders using the same Rust watcher. Verify Atom-only, Realization-only and mixed batches.
- Verify creation, edits, renames, moves and deletion through Realization staging. Verify recovery after restart or missed events, and isolation between two Projects.
- Record the exact source and successful C63 Local Release receipt.

## Execution receipt

Released source: `8841c9d8e1ae01ffb3bdb0535826f225aa2a15fa`; source tree: `2fe2136bf1951ff282195b5b17fc6247d5d334cf`.

The successful C63 Local Release receipt is `.anechoic_runtime/simple_local_release/reports/an-t-4201-structure-recovery.md` in the primary Project, SHA-256 `a54b4d3e198de7f372e74e7e08b4f5fc8bd2ba4d3a75e420b9e0ee7b85c9317e`.

C63 passed preflight, Static, Dev E2E and the packaged canary. It recorded projection reuse and image `sha256:173b4a5af72b4022c3614c25413f565cd90d643f59039531f5182ed56b538a4c`.

The released source and the mounted Project carrier are separate: the latter still reported `AN-S-3082@41` at delivery.

Host evidence on the released source used two isolated Projects, actual loaders and typed SQL. It covered Atom-only, Realization-only and mixed routing, creates, edits, deletes, moves and rename pairs, trace and binding changes, startup and lost-coverage recovery, and equality of the unrelated Project.

A real Component Manifest change refreshed generated Structure and changed the binding outcome. During lost coverage, a further Component change recovered to `EX-S-7@3`; the unrelated Project stayed unchanged.

Host artifacts: `/Users/am/.bb/thread-storage/thr_v47df8cu78/4201-current-qualification/host-8841c9-restart.evidence.json` and `/Users/am/.bb/thread-storage/thr_v47df8cu78/4201-current-qualification/host-8841c9-structure-r2.evidence.json`.

The focused watcher and recovery tests passed 22 cases; see `/Users/am/.bb/thread-storage/thr_v47df8cu78/4201-current-qualification/8841c9-focused-python.log`.

A separate instrumented canary used a synthetic Example Project and the exact released image. Atom-only, Realization-only, mixed rename and lost-coverage cases passed.

The observer recorded one watcher and its replacement on recovery, the applicable loader calls per batch, old and new SQL paths, and final file hashes.

Evidence: `/Users/am/.bb/thread-storage/thr_5je2jn33zw/an-t-4201-884-observer-run/4201-packaged-evidence.json`, SHA-256 `d56d30b6962105b10c908dbf9b5f04e2e3250f444e58ace3936437ce843112fd`.

The observer container and its anonymous volume were removed after capture.
