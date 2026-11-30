---
atom_family: TKT
atom_id: AN-T-4134
container:
  atom: AN-T-4147
priority: 2
context:
  template: task
  label: Task
state:
  status: draft
  version: 1
  updated_at: '2026-11-29T15:01:28+00:00'
---

## Summary

Isolate the Orchestrator Beta Runtime

## Work

Isolate C68 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Preserve startup and job coordination, status, cancellation and
results. Start and monitor other Runtimes through their contracts.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Runtime boundary

AN-S-3337@42 declares C68 as Layer 5, peer-closed. C68 owns
startup, watcher and job coordination, worker lifetime, and shared
Project leases. Its standalone and shared peer owners supervise the
bound processes. Its jobs entry serves HTTP over a private Unix socket.

C68 calls C69 for snapshot and lifecycle work, C71 for database
admission and queries, and C53 for Project admission. C91 calls C68
through the jobs and owner contracts. Runtime implementations use
process calls. Shared C15 contracts and C30 adapters stay in process.

## Verification

All 52 production Python files compiled. All three entry points
loaded with foreign Runtime imports blocked. The standalone jobs
process answered its Unix socket health request and stopped cleanly.

All 159 C68 tests passed, including process startup, real Kernel
admission, native watcher and polling refresh, lifecycle, cancellation,
and Archive and Graph coordination. A silent warm Worker health
probe now observes owner shutdown with deadlines disabled.

The current packaged image serves the current Studio path. The C68
suite verifies Beta behavior through its actual host processes.

## Local Release

C63 run `stage1-4134-main` qualified
`145b5276ee6d5fe0001d1b15a7836ca9a393c531`. Preflight, Static,
Dev E2E, and packaged smoke passed on that source. Static required
Import Ownership and Manifest Code Access.

The first Dev E2E passed 123 browser cases. The new Project proposal
AN-T-4154 changed the target inventory during the gate. C63 rejected
that evidence. The documented continuation retained the source and
Static evidence. All 123 browser cases passed again. Packaged smoke
reused the Dev E2E database.

The pinned target Manifest SHA-256 was
`63c51090ac1c213a9591cabe327a44e7a57868ca10e84db6b0aa94bb7105dd4b`.
Image
`sha256:e11c3e865fef231e5055fa2d9badc73d4edad50f6536cb7011ee6ccc89110240`
replaced the previous runtime on port `7777`.
MCP reached Ready at `2026-11-30T10:52:43.776+00:00`.

Workbench SQL confirmed 56,052 Atoms, including 50,324 Archived,
with zero ingestion issues. The enabled Import Graph returned 3,353
`import_nodes`, 14,627 `module_imports`, and 41,904 `import_edges`.
Workbench admitted AN-S-3037@25 and AN-S-3337@42 as Current.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4134-main.md`
records the exact container and gates. C63 reported
`completed_with_cleanup_pending` for retained test images and a
container with unproven Project ownership.
