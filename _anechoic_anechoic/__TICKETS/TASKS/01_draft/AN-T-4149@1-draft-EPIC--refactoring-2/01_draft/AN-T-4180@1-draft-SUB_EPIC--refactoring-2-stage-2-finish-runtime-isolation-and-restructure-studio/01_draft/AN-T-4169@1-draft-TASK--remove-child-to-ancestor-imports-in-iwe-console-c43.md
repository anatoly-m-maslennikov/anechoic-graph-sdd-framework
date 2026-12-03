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
  updated_at: '2026-12-01T11:06:40.695170+00:00'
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

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Trace the C43 IWE Web imports and affected frontend, Backend, Codex
extension and Import Graph tests. Check the resolved imports and preserve
the scanner ownership, reporting rules and affected coverage.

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

## Stage 2 verification

The final scoped scan found zero resolved child-to-ancestor imports
in C43, including C61. This clears the 16 remaining test occurrences
and one frontend implementation pass-through on the Stage 2 baseline.
The complete resolved inventory fell from 175 to 158. Import
Ownership and strict Manifest Code Access pass for the changed C43
scope.

The 43 frontend tests and 26 focused Python tests passed. C96 now
runs all seven moved C61 CLI cases. Four Console formal driver cases
passed. Two C21 pin failures also reproduce on the unchanged baseline.

The exact source contains Active AN-S-3045@44, AN-S-3058@10,
AN-S-3059@74, AN-S-3060@21, AN-S-3082@41, and AN-S-5211@2.
AN-S-3372@13 answers AN-S-3060@21. The live carrier bytes match
the sealed source.

C63 run `an-t-4169-console-test-imports` completed on
`8cb40af2255245da34929ce71b79ae87a66d4840`. Preflight, 68 Static
tests, 123 Dev E2E browser cases, and 17 packaged smoke tests passed.
The packaged runtime used Rust and reused the Dev E2E database.
The official Continue retained the passed gates on the same source
after the first image build stopped on a Cargo registry error.

Image `sha256:42fc71336f6bbf1a7adf8bbb9d21cb19b0fb6ca2933156cc7648d377c908756c`
is healthy on port 7777. MCP and SQL both report 56,284 Atoms,
including 50,512 Archived, with zero ingestion issues.
Ready at 2026-12-01T11:05:06.107Z. C63 reports 2,339.101 seconds
to Ready across the first attempt and Continue, with 401.490 seconds
for production startup using the existing database.

Receipt `.anechoic_runtime/simple_local_release/reports/an-t-4169-console-test-imports.md`
records the exact source, image, passed gates, and delivery.
