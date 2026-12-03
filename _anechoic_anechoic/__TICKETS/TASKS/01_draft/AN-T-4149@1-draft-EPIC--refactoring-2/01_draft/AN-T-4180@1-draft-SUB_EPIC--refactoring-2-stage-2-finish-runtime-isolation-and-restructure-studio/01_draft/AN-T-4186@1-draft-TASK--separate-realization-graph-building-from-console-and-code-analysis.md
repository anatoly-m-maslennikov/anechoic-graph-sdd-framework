---
atom_family: TKT
atom_id: AN-T-4186
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:12:28.667496+00:00'
---
## Summary

Separate Realization Graph building from Console and Code Analysis

## Work

After AN-T-4140, have the Orchestrator run C61 independently on staged Realization Graph facts and published Structure. Publish graph and Call Graph results through the DB Server. C73 computes code and test metrics and runs Lean trace checks using published inputs. C75 owns formal workflow Mermaid generation.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Check graph SQL parity and C61 readiness before C73 metrics complete.
Trace Code Analysis to the pinned workflow and Console graph reads through
the API Backend.

## Definition of Done

- Verify graph SQL parity and independent graph readiness when metrics run later. Verify Code Analysis reads the pinned workflow and that Console obtains graph data through the API Backend.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

## Execution receipt

AN2 completed C63 Local Release `an-t-4186-stale-guard` on source
`fa1ce3f3d1eda67ffe7ba81ff9a992d1195af6f2`, tree
`f43451216cd45ee4fa2a6c63504ea6632fdf45fd`. The release receipt is
`.anechoic_runtime/simple_local_release/reports/an-t-4186-stale-guard.md`,
with SHA-256
`548169861074ba287cbbfabc6f94fc1299f4b74cc4764d3f609a5cfa9af62cd5`.

Preflight, Static, Dev E2E Canary, and Verify Candidate Canary passed
on the exact source. Dev E2E passed 87 Workspace and 36 Project browser
cases. Packaged verification confirmed database reuse and the Rust poll
watcher.

The isolated Graph checks verified Current and Beta SQL parity, Call Graph
reads through the Console API Backend, Graph readiness while C73 was
paused, and rejection of stale enrichment. The pinned C75 workflow Lean
check matched the translation; its semantic finding remains unresolved.

The receipt records production MCP as healthy on port 7777, with image
`sha256:9159908071796d59c1afa19bd8eebfad5eda3f610bbf84f39f604500a4215059`
and container
`91f1406614f2bd26c5de06a4e54affe1decca0b95a63cfe72261993fddde88ef`.
AN2 observed Archive complete, zero ingestion issues, and 56,335 Atoms,
including 50,534 Archived.

C63 final cleanup removed the explicitly protected failed-run image
`sha256:3e9b418810eeacb44ed755cc9e9a008389f2bf04cadd3992525838e678c29771`
contrary to its preservation instruction. AN2 confirmed the image is absent.
The failed run's source, staging, journal, receipt, and traces remain; the
image was not rebuilt.
