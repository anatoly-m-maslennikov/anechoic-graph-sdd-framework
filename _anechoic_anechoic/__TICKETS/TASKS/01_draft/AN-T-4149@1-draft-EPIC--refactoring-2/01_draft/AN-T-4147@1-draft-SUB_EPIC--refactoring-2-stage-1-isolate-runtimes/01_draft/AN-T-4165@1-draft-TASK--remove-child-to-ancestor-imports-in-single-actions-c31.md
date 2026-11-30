---
atom_family: TKT
atom_id: AN-T-4165
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: "2026-11-30T19:15:33.211475+00:00"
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
