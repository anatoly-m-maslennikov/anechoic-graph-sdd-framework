---
atom_family: TKT
atom_id: AN-T-4151
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T04:17:29.704018+00:00'
---

## Summary

Promote the Rust Atom Loader to the main Studio load path

## Work

Use the existing Rust Atom Loader on Studio's main Atom load path
through the C30 boundary. Use the parity and Workbench readiness
criteria in AN-T-4153. Keep the existing Graph flow for this checkpoint.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use AN-T-4153 to check main-path Rust loading through C30 at startup and on
incremental updates. Check standalone isolation, Workbench results and
source errors, and the existing Graph behavior.

## Definition of Done

- Main-path startup and incremental loads use the Rust Atom Loader.
- Workbench queries and source errors match the expected Atom results.
- The Atom Loader starts independently and has zero implementation
  imports into another Runtime. Existing Graph behavior passes its checks.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Verification

- Python and Rust returned the same exact Workbench results for cold
  startup, unchanged restart, offline add, edit and delete, and a live
  watcher update. The full comparison matched 56,214 Atoms and 114,486
  admitted edges. The deliberate malformed carrier gave the same error.
- C63 Local Release `an-t-4151-rust-loader-r2` accepted source
  `8fabb98926e2e9e37e30c57a7dcbe9c2cfa0313a`. Its image was built from
  `9de0c52b9718b25190e72cdd00474d240d638898` before the final test fixture
  fix. Image:
  `sha256:8ed04c285fadea1b55aba736bf6d34f3b0da1fa6c1d21c3c7b30048f185b97de`.
  Static, Dev E2E with 123 browser cases, and packaged smoke passed.
  Both canaries observed Rust. Packaged smoke reused the Dev E2E database.
- Production reached Ready on port 7777 with zero ingestion issues.
  The SQL endpoint retained the existing Import Graph tables.
  Receipt: `.anechoic_runtime/simple_local_release/reports/an-t-4151-rust-loader-r2.md`.
