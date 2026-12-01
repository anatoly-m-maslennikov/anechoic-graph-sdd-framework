---
atom_family: TKT
atom_id: AN-T-4169
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T00:57:52.567652+00:00'
---
## Summary

Remove child-to-ancestor imports in IWE Console (C43)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 29 implementation and 16 test occurrences.
Clean up IWE Web imports and the affected frontend, Backend, Codex extension, and Import Graph tests. Keep the scanner and its reporting rules with their owner.

The isolation Task is AN-T-4136. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C43.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.

## Implementation verification

The C43 implementation scan fell from 29 occurrences to zero.
The Test Package scan still reports 16 occurrences in AN 3's scope.
The audited source is in commit `9c82d59e6e`. All 43 frontend
tests passed. Import Ownership and Manifest Code Access passed.

AN-S-3060@19 declares the approved selectors. AN-S-3372@11
answers that exact revision. Commit `779e8bcc5b` pins both
revisions for the formal browser tests.

## Local Release

C63 run `stage1-4169-main` qualified source
`779e8bcc5b9fa0ba63b98ee12e48bc8af652558d`. All 72 Static tests,
123 browser cases, and 18 packaged canary tests passed. Packaged
smoke reused the Dev E2E database.

Image
`sha256:b3289a200e265e8c1b175821df62c19db98bdb848d002996d83cc9223d8c22b7`
replaced the prior image on port `7777`. Studio reached Ready at
`2026-11-30T17:23:39.632Z` with a 3 GiB memory limit.
`SELECT count(*) FROM atoms` returned 56,108, matching the source
index. Studio reported zero ingestion issues. The three SQL
Import Graph tables returned 3,354 nodes, 14,635 module imports,
and 41,908 edges.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4169-main.md`
records the exact source, image, and delivery. C63 marked cleanup
of older resources pending.
