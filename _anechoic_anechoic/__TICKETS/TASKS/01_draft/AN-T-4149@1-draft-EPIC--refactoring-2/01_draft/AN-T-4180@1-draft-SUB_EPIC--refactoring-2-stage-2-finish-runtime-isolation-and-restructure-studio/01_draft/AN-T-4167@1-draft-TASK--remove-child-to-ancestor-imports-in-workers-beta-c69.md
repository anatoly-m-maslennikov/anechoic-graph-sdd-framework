---
atom_family: TKT
atom_id: AN-T-4167
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T09:27:37.904390+00:00'
---
## Summary

Remove child-to-ancestor imports in Workers Beta (C69)

## Work

AN 8.1 owns this cleanup in its separate worktree. The first scan
found 0 implementation and 16 test occurrences.
Use the supported worker and Manifest build entries and keep test fixtures in their owning Test Packages. Verify the real worker process boundary.

The isolation Task is AN-T-4133. Keep its process contracts
and Manifest grants in force. Coordinate any required grant
change and C63 Local Release with the Stage 1 owner.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use the supported worker and Manifest build entries for the C69 tests.
Check collection and the affected fixtures in their owning Test Packages.
Use the real worker process check to verify the AN-T-4133 boundary.

## Definition of Done

- The resolved Static report shows zero child-to-ancestor
  `__shared` imports in C69.
- The affected behavior tests, Import Ownership, and Manifest
  Code Access pass.
- Record the baseline, result, and scoped commit. The Stage 1
  owner records the exact C63 receipt after integration.

## Stage 2 verification

C69 resolved Test Package imports of an ancestor entry fell
from 16 to zero. Implementation stayed at zero. Scoped Import
Ownership and Manifest Code Access passed. The Worker and
Manifest Build process entries retain their arguments and
behavior. Seventy scoped cases and 50 subtests passed on the
first run. The other seven cases passed after fixture fixes.

The active Manifest revisions are AN-S-3334@45, AN-S-3069@79,
and AN-S-3341@7. The Manifest Build binding pins @7. Its previous
body is preserved at Archive AN-S-3341@8, and @6-draft is unchanged.

C63 run `an-t-4167-worker-test-imports` qualified source
`f6d36bec09c7765008ff9e09a2bae75d4ad5e21d`. Preflight, 68 Static
tests, 123 browser cases, and 17 packaged smoke checks passed.
Packaged smoke confirmed Rust capture and reused the Dev E2E
database.

Image
`sha256:0fa3611e0479c87e3287fea31c67b97eeb181bb0ee5b45d6e52661a34dd8096c`
reached Ready on port 7777 in 1,114.956 s, with production
database reuse. MCP and SQL agreed on 56,275 Atoms, including
50,504 Archived, with zero ingestion issues. The running
container retains 3 GiB RAM and 1.5 GiB swap.

Receipt `.anechoic_runtime/simple_local_release/reports/an-t-4167-worker-test-imports.md`.
