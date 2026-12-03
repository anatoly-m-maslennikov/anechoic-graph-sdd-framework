---
atom_family: TKT
atom_id: AN-T-4139
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T03:20:46.059867+00:00'
---

## Summary

Support Runtime and peer boundaries in the Model and Spec Engine

## Work

Apply the reviewed C9 Model declarations for Component layers,
peer-open and peer-closed access, and Runtime Components. A Feature
has local rank L0. Runtime status is independent of the Component's
import rank.

Extend C75 Spec Engine and its Manifest readers to validate those
declarations. Resolve the Runtime that hosts each Component, the
Runtime entry point, and its separate call rank and peer policy.
Validate each Runtime's named interfaces and declared state ownership.

Migrate the existing Programmatic Component Manifests in their
canonical locations. Use one Runtime per executable root Component,
with separate worker Runtimes for the non-adapter Tool Components.
Record which Runtime hosts each nested Component and each adapter.

Use the declared ownership to check realized imports and to validate
call edges once the Call Graph supplies them.
Reject implementation imports across Runtime boundaries. Check
that peer-closed callers reach only lower-ranked siblings and that
peer-open callers can reach same-rank siblings through declared
Code Access or call contracts. Report violations with source evidence.

Use the C50 Model Generator review path for the changed Component
Manifest constraint.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Tie the C50 review and C75 compilation to the Runtime host, L0 Feature,
import rank and call rank declarations. Compare allowed and forbidden edges
against the compiled Model and check the defaults outside the migration.

## Definition of Done

- The reviewed Model compiles and Studio admits the new fields.
  Migrated Manifests resolve to their intended hosts, layers and peer
  policies. Manifests outside the migration retain their admitted defaults.
- Tests cover L0 Features, Runtime ownership, and independent
  import and call ranks. They exercise allowed and forbidden edges,
  including cross-Runtime imports and peer-closed sibling calls.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Verification

- C63 Local Release `an-t-4139-lifecycle-r7` qualified source
  `93a8e9a3adb04191d75c2d3316fffd2295961c1a` and image
  `sha256:f74b4968ec0faafbab79cc3dba474b887a9221c342167663bc6cd21591f16857`.
  It delivered to port 7777. Preflight, 65 Static tests, Dev E2E
  including 123 browser cases, and packaged smoke passed.
- Production MCP reported zero ingestion issues. The admitted
  `AN-S-4914@6` restored `AN-T-1002@1` as an Active Analysis Report.
  Native Draft and Status writes completed and were read back.
- The live C93 Structure matched all 41 planned Manifest revisions,
  80 Component host assignments, and 12 Runtime owners. All 12 exact
  Solutions are Active with their reviewed bodies and ANSWERS links.
  Nine focused boundary tests and seven subtests passed on the R7 source.
- Archive receipts preserved the old payloads under these refs:
  `AN-S-4934@1` → `AN-S-4934@4`, `AN-S-5016@1` → `AN-S-5016@4`,
  `AN-S-5017@1` → `AN-S-5017@3`, and `AN-S-5028@1` → `AN-S-5028@3`.
- Static retains report-only Code Access findings for the merged
  lifecycle Packages and shared Tool error formatter.

- Final Local Release `an-t-4139-activated` qualified source
  `2f928f3614370ba5bb4878c5e6f7eeeb4affc66e` and image
  `sha256:fb4e12286e743e27b23c1baf602ce90815a360f9494aa62fdd1eec76934fd657`.
  Preflight, 65 Static checks, Dev E2E with 123 browser cases, and
  packaged smoke passed. Production reached Ready on port 7777 with
  56,222 indexed Atoms and zero ingestion issues. The installed Structure
  matched all 41 exact Manifests, 80 Components, and 12 Runtime owners.
  The exact C88 replay passed with the activated pins and stale-carrier
  and swapped-effect controls. Receipt:
  `.anechoic_runtime/simple_local_release/reports/an-t-4139-activated.md`.
