---
atom_family: TKT
atom_id: AN-T-4127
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

Isolate the Single Actions Runtime

## Work

Isolate C31 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Preserve the Atom, Scope Unit, Projection, Journal, Project and
Queue Action contracts used by the Studio path.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Implementation

C31 is a peer-closed Runtime at Layer 2. Its named lifecycle entry
accepts one admitted action and returns its outcome and file effects.
C69 sends both cold and warm requests to this process. C69 keeps
carrier delta capture and publication under its existing contract.

C35 owns Atom writes, their locks, and the local query-reader channel.
C37 owns the entity tree, contract graph, and subject projection
commands. These commands use the same captured and admitted inputs.
C30 supplies the read-only workflow pins and typed Model field syntax.

C31 calls C53 for admitted Model data. The Model process accepts
both generation pins and admitted inline descriptors. This preserves
the established lifecycle request forms across the process boundary.

## Verification

The moved action packages passed 248 tests and 152 subtests in the
isolated rehearsal. Import Ownership and Manifest Code Access passed.
The 34 lifecycle tests and six typed-Model tests passed. The C31
lifecycle entry and all three projection commands loaded without
importing another Studio Runtime. The wider Tools suite reproduced
the same five failures and six fixture errors as the baseline.

The Compiler Seed revision to retire unused aliases requires a
Summary on its predecessor. Both checks passed with the current
Seed AN-S-3089@9.

## Local Release

C63 run `stage1-4127-main` qualified
`4dd678029e92935512a9dfde07d8abd0ad25f4be`. The first Static attempt
found a Ruff import placement error in a moved Workflow test. C63
continued on the repaired source. Preflight, Static, Dev E2E, and
packaged smoke passed on that exact source.

Static required Import Ownership and Manifest Code Access. All 123
browser cases passed. Packaged smoke reused the Dev E2E database.

Image
`sha256:3f169a8b8b655b98ad4ca6be1e738ef407f2ee91daeecfc6cfc93ad73b03de1f`
replaced the previous runtime on port `7777`. MCP reached Ready at
`2026-11-30T07:11:45.945+00:00`. Workbench SQL returned 56,029
Atoms, including 50,302 Archived. Studio reported zero ingestion
issues and admitted AN-S-3071@6 as Active.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4127-main.md`
records the exact source, gate proofs, and running container.
C63 reported `completed_with_cleanup_pending` for retained test
images and a container with unproven Project ownership.
