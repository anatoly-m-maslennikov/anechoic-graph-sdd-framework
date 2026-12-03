---
atom_family: TKT
atom_id: AN-T-4185
container:
  atom: AN-T-4180
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-12-01T01:11:20.269778+00:00'
---
## Summary

Drive Model and Structure rebuilds from formal hashes in DuckDB

## Work

Expose formal section hashes in DuckDB views. Every 100 ms the Orchestrator compares them with the last successfully applied hashes in ops. Call C51 or C93 on new, changed or removed inputs. Rebuilders read one committed input generation and publish the output and applied hash together. Publish typed Model, templates, Status rules and Structure for lifecycle reads. Check and apply required folder renames through the Component lifecycle Tool before marking the Structure hash applied.

## Validation flow

Follow Stage 2 [Spec validation and evidence](../../AN-T-4180@1-draft-SUB_EPIC--refactoring-2-stage-2-finish-runtime-isolation-and-restructure-studio.md#spec-validation-and-evidence).
Give AN0 the Spec pins and contradictions for review and correction.
Implement and validate against the Specs that AN0 reviewed or corrected.

Check the formal-hash routes to C51 and C93 against the committed input
generation. Verify that prose edits skip jobs, stale or failed jobs preserve
the prior result, and retry can complete after the folder rename.

## Definition of Done

- Verify that prose edits skip rebuilds, formal edits trigger the relevant job, and stale or failed work preserves the previous result. Verify restart, removal and retry after an already-applied folder rename.
- C63 Local Release succeeds for the exact candidate. Record the source identity and Release receipt in this Task.

## Execution receipt

AN2 completed C63 Local Release `an-t-4185-locked-registry` on source
`504bc36d7e50b3f2abd9f498a9b15fe08dff9cf9`, tree
`ff681153f3e10d820bd599a53aba1ce8cb09f7a9`. C63 delivered version
`0.4.4.78` and image
`sha256:62311aa1b3c628463a4ba4d587f88df493b22a4a3e61b7b363348f6fc23b17a5`.

The official receipt is
`.anechoic_runtime/simple_local_release/reports/an-t-4185-locked-registry.md`
in the primary Project. Its SHA-256 is
`366575d14e0e27f8097eb81b599d9252198a18351db499600a4854051c122f75`.

### Release gates

Preflight, Static, Dev E2E Canary, and Verify Candidate Canary passed
on the exact released source. Dev E2E passed 87 Workspace and 36
Project browser cases. The packaged canary verified the Rust poll
watcher and reused the Dev E2E database.

### Disposable host verification

The host fixtures changed Project carriers through the normal C45
startup and watcher path. Prose edits skipped rebuilds. Formal edits
started the applicable Model or Structure job. The fixtures covered
removal and recovery on restart.

Stale and failed candidates preserved the previous committed output and
applied hashes. The Graph-enabled fixtures verified an admitted
Component directory move, re-staging of affected Atom and Realization
paths, and recovery after a lost reply.

The restart fixture stopped the host after the move. On restart, the host
checked the completed move and obtained a new re-stage receipt without
repeating the filesystem effect. C59 published the Structure and applied
hash together after the re-stage checks.

Host evidence includes `AN-T-4185-f43b-focused.log`,
`AN-T-4185-affected-graph-normal.log`, `AN-T-4185-restart-after-effect.log`,
and `AN-T-4185-graph-uds.log` in
`/Users/am/.bb/thread-storage/thr_j6gfswhs6j`. The released commit changes
only the Dockerfile from the host-tested `f43b035caab395b875786640e857300c5a1d8172`.

### Production startup observation

Production startup reused the admitted database projection. AN2 observed
MCP Ready on port 7777, Archive complete, and zero ingestion issues.
Live SQL returned 56,328 Atoms, including 50,534 Archived.

A Model worker was running at AN2's initial observation. The production
observation records startup readiness, database reuse, and worker activity.
The formal rebuild and rename evidence comes from the host fixtures.
