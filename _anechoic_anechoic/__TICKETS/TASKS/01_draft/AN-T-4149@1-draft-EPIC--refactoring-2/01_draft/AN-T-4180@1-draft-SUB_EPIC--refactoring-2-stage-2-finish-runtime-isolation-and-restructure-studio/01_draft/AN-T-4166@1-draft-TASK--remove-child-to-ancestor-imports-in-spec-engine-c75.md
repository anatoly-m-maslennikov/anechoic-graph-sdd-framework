---
atom_family: TKT
atom_id: AN-T-4166
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T08:48:52.290425+00:00'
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

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Trace C75 imports to the defining Model Generator, Model Validation and
Formal Specification Packages. Use the resolved Static result and the
relevant Lean and host checks. Preserve affected test IDs and coverage.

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

## Stage 2 verification

The 57 resolved C75 Test Package ancestor imports fell to zero.
Implementation stayed at zero. Tests use the defining formal operations
and existing Model, Structure, and verification Package entries.
The C75 process entry remains unchanged.

Scoped Import Ownership and Manifest Code Access passed. The sealed
source includes 21 exact Manifest revisions, including AN-S-3089@12,
and ten rebound Solutions. The Lean and dependent-pin packs passed 54
cases and 76 subtests. CLI reachability passed 3 cases and 6 subtests.
Two existing C50 diagnostic assertions reproduced identical baseline
failures. CS1 required guarded publication to retain its legal title
format and preserve its Archive.

C63 `an-t-4166-spec-engine-test-imports` qualified
`383fa51a3afff86c9f1df013e26a966272a523fa` with 68 Static tests, 123
browser cases, and 17 packaged smoke tests. Smoke confirmed Rust capture
and reused the Dev E2E database.

Image
`sha256:cd4d2514c1aa2363fc80538132a7dd8c03c64e14238a51f81ae03a78dc61d930`
reached Ready on port 7777 in 931.795 s. MCP and SQL reported 56,271
Atoms, including 50,501 Archived, with zero ingestion issues.

Receipt: `.anechoic_runtime/simple_local_release/reports/an-t-4166-spec-engine-test-imports.md`.
