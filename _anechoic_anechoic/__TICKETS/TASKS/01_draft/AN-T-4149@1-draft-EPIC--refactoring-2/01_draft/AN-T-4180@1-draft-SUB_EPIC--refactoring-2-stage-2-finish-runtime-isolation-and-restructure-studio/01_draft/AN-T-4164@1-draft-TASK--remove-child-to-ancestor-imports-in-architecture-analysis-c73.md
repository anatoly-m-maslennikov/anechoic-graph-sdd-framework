---
atom_family: TKT
atom_id: AN-T-4164
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T07:20:38.159550+00:00'
---
## Summary

Remove child-to-ancestor imports in Architecture Analysis (C73)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 0 implementation and 1 test occurrences.
Replace the C76 metrics test's ancestor import with the supported metrics entry. Keep the same assertions.

The isolation Task is AN-T-4126. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C73.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.

## Stage 2 verification

C76 now tests the existing C73 `architecture_analysis` worker and its
`code_rows` request over JSON Lines. The metric fixtures and successful
assertions are unchanged. The malformed-input test checks the declared
worker error envelope.

The resolved C73 report went from one Test Package occurrence to zero.
Implementation stayed at zero. All three focused tests passed. Scoped
Import Ownership and Manifest Code Access found zero denials. The Active
AN-S-3391@8 and AN-S-3396@6 declarations cover the request.

C63 `an-t-4164-metrics-test-entry` qualified
`cf088e7a25ea0b2f6e4c8aac8c57f15f38393de4` with 68 Static tests, 123
browser cases, and 17 packaged smoke tests. Smoke confirmed Rust capture
and reused the Dev E2E database.

On port 7777, image
`sha256:cf5913cd94f42001f128a9842e2183b7c162b37b35c069f30b60df8cb3b7de43`
reached Ready in 876.995 s. MCP and SQL reported 56,238 Atoms, including
50,468 Archived, and zero ingestion issues.

Receipt: `.anechoic_runtime/simple_local_release/reports/an-t-4164-metrics-test-entry.md`.
