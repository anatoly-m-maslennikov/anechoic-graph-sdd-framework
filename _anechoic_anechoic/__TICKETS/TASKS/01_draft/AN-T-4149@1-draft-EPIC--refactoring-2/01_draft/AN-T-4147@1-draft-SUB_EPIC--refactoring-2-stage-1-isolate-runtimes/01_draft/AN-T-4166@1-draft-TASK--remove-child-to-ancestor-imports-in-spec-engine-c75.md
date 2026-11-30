---
atom_family: TKT
atom_id: AN-T-4166
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: "2026-11-30T18:34:17.467911+00:00"
---
## Summary

Remove child-to-ancestor imports in Spec Engine (C75)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 15 implementation and 57 test occurrences.
Resolve Model Generator, Model Validation, and Formal Specification imports through their defining Packages. Run the relevant Lean and host tests.

The isolation Task is AN-T-4132. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C75.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.

## Implementation verification

The C75 implementation scan fell from 15 occurrences to zero.
The Test Package scan still reports 57 occurrences.
The cleanup uses the defining Packages and the approved
Code Access grants. The five Manifest revisions and four
Solution ANSWERS links are Active. The executable and test
pins use the exact published versions and hashes.

## Local Release

C63 run `stage1-4166-main` qualified source
`89512464f4315efbbb059d621c0304b01cf233eb`. Import Ownership and
Manifest Code Access passed. All 72 Static tests, 123 browser
cases, and 18 packaged smoke tests passed. Packaged smoke
reused the Dev E2E database.

Image
`sha256:1f23724a8a333ec08e37c5b8e570382092e94c2748fdb856a00498e76f158e50`
replaced C43 on port `7777`. Studio reached Ready at
`2026-11-30T18:31:02.910Z` and ran with a 3 GiB memory limit.
`SELECT count(*) FROM atoms` returned 56,122, matching the
live index. Studio reported zero ingestion issues.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4166-main.md`
records the exact source, image, and completed delivery.
