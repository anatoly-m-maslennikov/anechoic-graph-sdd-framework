---
atom_family: TKT
atom_id: AN-T-4163
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T07:03:33.915468+00:00'
---
## Summary

Remove child-to-ancestor imports in Kernel Mixer Beta (C67)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 0 implementation and 50 test occurrences.
Use the supported C71 interfaces and test helpers within the authorized Test Packages. Exercise the real database entry.

The isolation Task is AN-T-4123. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Compare the resolved C67 Static result for the affected Test Packages.
Preserve test IDs and coverage through the supported C71 interfaces and
helpers. Re-run collection and the fixtures that use the real database entry.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C67.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.

## Stage 2 verification

The resolved C67 scan went from 50 Test Package findings to zero.
Implementation stayed at zero. C71 keeps one private Test Package
fixture and its registered suite entry. The in-process tests use
the defining Database Server module. The declared CLI, arguments,
and Python exports still resolve to the same implementation.

Commits `418fd955d9` and `a867dc3c94` preserve the fixture and
implementation syntax. All 147 C71 tests and 78 subtests passed.
The sealed real-socket CLI checks also passed. Scoped Import Ownership
and Manifest Code Access report zero. AN-S-3333@45 declares the routes.

C63 run `an-t-4163-beta-kernel-test-imports` qualified source
`394b12085d4aff978d9834d2b93efb585c53802c`. Preflight, 68 Static
tests, Dev E2E with 123 browser cases, and packaged smoke passed.
Packaged smoke verified Rust Atom capture and Dev E2E database reuse.

OrbStack installed image
`sha256:0832b673894772538a88080ac98ac7e79facb23095bc7a9d998a943dd75b25d8`
on 7777. Ready at 955.845 s, with 189.342 s of runtime startup.
Live MCP and SQL agreed on 56,238 Atoms, including 50,468 Archived,
with zero ingestion issues. Receipt
`.anechoic_runtime/simple_local_release/reports/an-t-4163-beta-kernel-test-imports.md`.
