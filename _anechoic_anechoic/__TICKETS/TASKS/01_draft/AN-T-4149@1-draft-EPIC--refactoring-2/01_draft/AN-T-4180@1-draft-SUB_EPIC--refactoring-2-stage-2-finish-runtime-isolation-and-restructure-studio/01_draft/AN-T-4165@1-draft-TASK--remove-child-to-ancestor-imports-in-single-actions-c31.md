---
atom_family: TKT
atom_id: AN-T-4165
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T07:44:32.648902+00:00'
---
## Summary

Remove child-to-ancestor imports in Single Actions (C31)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 45 implementation and 14 test occurrences.
Use the defining lifecycle, validation, and Entity Graph Packages. Preserve the tested action results and source checks.

The isolation Task is AN-T-4127. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Trace C31 imports to the defining lifecycle, validation and Entity Graph
Packages. Use the resolved Static result and the affected action and source
checks to confirm the same tested behavior.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C31.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.

## Implementation cleanup

The audit found zero C31 implementation occurrences, down from 45.
Across Tools (C16), implementation occurrences fell from 56 to zero.
C31 still has 14 Test Package occurrences. C16 has 36 in total.
Those remain in the Test Package cleanup. The same four assertions
failed before and after in the affected suite. The other 245 passed.

The four approved Manifests are Active at AN-S-3056@75,
AN-S-3069@76, AN-S-3076@8, and AN-S-3078@8. The previous-image
codec mount includes the Carrier Status module.

## Local Release

C63 run `stage1-4165-main` qualified commit
`1d9353441c2a065ae09273a126d7d0e61415a2e7`. Import Ownership and Manifest
Code Access passed. All 72 Static tests, 123 browser cases, and
18 packaged smoke tests passed. Packaged smoke reused the Dev E2E
database. The project-wide ancestor-import count fell from 434 to 378.

Image `sha256:f9ebf02ff8a6b4307ec6c020e32624cd0add0db47a29ccdba3c0c37a316c102f`
replaced the previous runtime on port `7777`. Studio reached Ready at
`2026-11-30T19:12:39.830+00:00`. The live index and `SELECT count(*) FROM atoms`
both returned 56,128 Atoms, with zero ingestion issues.
The runtime retains the 3 GiB memory limit.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4165-main.md` records completed delivery.

## Stage 2 verification

C35 runs the Graph Rule tests from the Test Package beside the validator.
C37 uses the defining projection, view, and contract entries. The
contract renderer moved to its owning Package. The existing CLI and
tested outputs are unchanged.

The resolved C31 report went from 14 Test Package occurrences to zero.
Implementation stayed at zero. All 80 affected cases passed before the
change. Afterward, 237 C35 and C37 tests and the 24-case Graph Rule runner
passed. The wider run omitted one unchanged test with a pre-existing
collection error for the retired Project Tools test support path.

Scoped Import Ownership and Manifest Code Access passed. Active
AN-S-3076@11 and AN-S-3078@9 grant the exact routes. Source change:
`8430d996cbfe7b1c65bcaa38a4d4ef3c5ac797ae`.

C63 `an-t-4165-single-action-test-imports` qualified
`2b90b62d69cf26742bc9671a9ec3fb3f4d65b42c` with 68 Static tests, 123
browser cases, and 17 packaged smoke tests. Smoke confirmed Rust capture
and reused the Dev E2E database.

Image
`sha256:26b26efe96513dc9ebfe6ba6f7453b41f698551d7512d498f805a6830d2bdaab`
reached Ready on port 7777 in 861.13 s. MCP and SQL reported 56,240
Atoms, including 50,470 Archived, with zero ingestion issues.

Receipt: `.anechoic_runtime/simple_local_release/reports/an-t-4165-single-action-test-imports.md`.
