---
atom_family: TKT
atom_id: AN-T-4162
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T06:37:29.130242+00:00'
---
## Summary

Remove child-to-ancestor imports in Kernel Mixer (C59)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 28 implementation and 4 test occurrences.
Route Kernel imports to their defining Packages. Keep database, process, and schema behavior covered.

The isolation Task is AN-T-4152. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Trace C59 imports to their defining Packages under AN-T-4152. Compare the
resolved Static report and retain the affected database, process and schema
coverage when changing the imports.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C59.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.

## Implementation verification

Commit `0d194afb7a` moves 28 implementation imports to the
defining C59 Packages. Workbench retains the same Kernel
behavior. AN-S-3047@39 records the 44 approved private
selectors. The resolved scan found zero C59 implementation
findings and four Test Package findings. All 100 affected
tests passed. Test cleanup remains in AN 3's scope.

## Local Release

C63 run `stage1-4162-main` stopped in Static on a fixed
60-second timeout in the Dev E2E source comparison. Commit
`ccff9c3b16382aba1037b4c9a236f68805494696` uses the public
Runtime Settings request timeout. Nine selector and resume
tests and the source timeout check passed.

C63 continued the same run and recorded Preflight, Static,
Dev E2E and packaged smoke on that exact commit. Static
passed 72 tests including both import checks. Dev E2E
and image build ran in parallel. All 123 browser cases
passed across the two groups. Packaged smoke reused the
Dev E2E database.

Image
`sha256:fbd798e887b98ecd05fdd52095807f64c055e5d7eaa435e311aa925dc1ba61a5`
replaced the previous runtime on port `7777`. MCP reached
Ready at `2026-11-30T16:13:52.410+00:00`. C63 measured
1393.638 seconds from the initial release start, including
the first Static attempt and continuation. The runtime has
a 3 GiB RAM limit.

Workbench returned 56,095 Atoms, including 50,350 Archived,
with zero ingestion issues. Import Graph returned 3,357
`import_nodes`, 14,665 `module_imports`, and 42,002
`import_edges`. AN-S-3047@39 was active.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4162-main.md`
records the exact gate and image evidence. C63 reported
`completed_with_cleanup_pending` for older resources.

## Stage 2 verification

The resolved C59 scan went from four Test Package findings to zero.
Implementation stayed at zero. Kernel tests now use the defining
entries. The Structure publication case runs in the C62 host Test
Package. CS3 retains its reader checks.

Code changes are test-only. The scoped commits are `bfb066975d`,
`b7034cb221` and `8e4aea2726`. All 11 affected tests and seven
subtests passed. Scoped Import Ownership and Manifest Code Access
both report zero findings. AN-S-3045@42, AN-S-3047@42 and AN-S-3088@27
declare the exact import grants.

C63 run `an-t-4162-kernel-test-imports` qualified source
`84a2ce76d94be6591306154c26276b01c26b3556`. Preflight, 68 Static tests,
Dev E2E with 123 browser cases, and packaged smoke passed. Packaged
smoke reused the Dev E2E database and verified Rust capture.

OrbStack installed
`sha256:9ff23a2677115ad4e718aa6e25273e7dcdee7dc15bde808503ceda7fd91f6d83`
on 7777. Ready at 866.33 s, with 197.499 s of runtime startup.
Live MCP and SQL agreed on 56,237 Atoms, including 50,467 Archived,
with zero ingestion issues. Receipt
`.anechoic_runtime/simple_local_release/reports/an-t-4162-kernel-test-imports.md`.
