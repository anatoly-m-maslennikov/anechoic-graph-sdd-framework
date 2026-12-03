---
atom_family: TKT
atom_id: AN-T-4184
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:07:35.253741+00:00'
---
## Summary

Publish Project generations atomically and recover ingestion issues

## Work

Implement AN-T-4179 Publication and recovery. Publish the applicable Model, affected projections, graph data, findings and issue updates in one Project transaction. Preserve Current admission behavior, including retaining a valid Atom with a disallowed edge omitted and diagnosed. On abort, keep the previous admitted generation queryable and persist input issues or runtime diagnostics separately. Deduplicate active issues. Clear resolved issues or issues whose inputs a complete scan proves out of scope. Retain issues for uninspected paths.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Use the two-Project control to trace generation and issue outcomes under
AN-T-4179. Check the rejected edge, prior generation after abort, unchanged
retry and issue recovery after removal, move and incomplete scans.

## Definition of Done

- Use two Projects with overlapping Atom IDs and different Models. Verify successful publication with a rejected edge, an aborted refresh, unchanged retry, recovery, removal, move and incomplete scan. Verify that the second Project stays unchanged.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

## Execution receipt

AN2 completed C63 Local Release `an-t-4184-atomic-generations` on source
`0bddaa2118d7147878d73587d616784b537bf852`, tree
`56b2291ac325f98521e0d0e29fef485bcae282fa`. C63 delivered version
`0.4.4.78` and image
`sha256:bc7ba42a3dba93948e51f217a257553cc2eb5a4dc4c8ba552a075f0adadbc7bb`.

The official receipt is
`.anechoic_runtime/simple_local_release/reports/an-t-4184-atomic-generations.md`
in the primary Project. Its SHA-256 is
`4018c10c354f2c99a7e4934023816617bebba46a2a1e599890ba15e42270983f`.
Preflight, Static, Dev E2E Canary, and Verify Candidate Canary passed
on the exact released source.

Disposable two-Project fixtures verified overlapping Atom IDs under
different Models, rejected-edge publication, aborted admission, unchanged
retry, recovery, move, removal, and incomplete coverage. The second
Project stayed unchanged.

The same fixtures verified concurrent direct SQL in disk and memory modes.
Both readers saw the last committed generation while admission was paused.
The writer remained serialized, and rollback preserved the prior generation
and recorded a diagnostic. The focused run passed 35 tests.

The disposable host run passed 17 cases, including watcher coverage loss,
Structure recovery, and projection reuse after reopening the unaffected
Project. The source and verification evidence are recorded in
`/Users/am/.bb/thread-storage/thr_mbmyvgsbqh/AN-T-4184-seal.json`.

Production startup reused the admitted database projection. AN2 observed
MCP Ready on port 7777, Archive complete, and zero ingestion issues.
Live SQL returned 56,328 Atoms, including 50,534 Archived.
