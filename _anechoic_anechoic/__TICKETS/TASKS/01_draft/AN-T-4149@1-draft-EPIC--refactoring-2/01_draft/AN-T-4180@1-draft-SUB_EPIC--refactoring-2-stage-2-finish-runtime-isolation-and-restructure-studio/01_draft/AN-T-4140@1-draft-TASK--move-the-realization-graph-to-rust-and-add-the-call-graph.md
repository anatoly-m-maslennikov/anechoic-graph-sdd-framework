---
atom_family: TKT
atom_id: AN-T-4140
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T05:22:11.308809+00:00'
---

## Summary

Move the Realization Graph to Rust and add the Call Graph

## Work

Complete the C61 Rust path from AN-T-4143 and make it the Studio
Realization Graph producer. Reuse staged source facts and preserve
the current import and realization contracts.

Add a Call Graph with stable caller and target identities, call
site, Runtime and interface when known, and resolution status.
Use explicit Runtime boundary calls and supported static source
evidence. Keep dynamic and ambiguous targets unresolved.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use the Studio entry point to compare full and incremental graph SQL,
diagnostics and incomplete builds. Trace known calls to the admitted Runtime
Model and retain source evidence for unresolved call sites.

## Definition of Done

- Rust produces the published graph through the existing Studio
  entry point. Full and incremental SQL results, diagnostics, and
  incomplete-build behavior match the applicable graph contract.
- The Call Graph shows known boundary calls and unresolved call
  sites. Call evidence resolves to the admitted Runtime Model.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Verification

- The frozen Project's watcher staged one changed source. Its seven SQL
  graph tables matched a full rebuild. The evidence includes a resolved
  C73 IPC endpoint and an unresolved callback.
- Python and Rust matched all 123,080 call-site rows, 2,642 shared-language
  Source records, and their import occurrences. Rust adds coverage for
  native languages that were unsupported in the Python lane.
- C63 Local Release `an-t-4140-rust-realization` qualified source
  `8705706a6dcf246f5125584b8601c8dbf0de2a68` and image
  `sha256:a9080d8231f6f7e8c8e495b1a7db942fabb9614960c4aefec48f73f4c6b8724b`.
  Static, 123 browser cases, and packaged smoke passed. Production is
  Ready on port 7777 and reused its database.
- Live Workbench returned 56 parsed Rust Modules and 116,280 call sites,
  including 11,752 resolved and 104,528 unresolved. The SQL contract
  is AN-S-5171@3. Receipt:
  `.anechoic_runtime/simple_local_release/reports/an-t-4140-rust-realization.md`.
