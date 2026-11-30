---
atom_family: TKT
atom_id: AN-T-4128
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

Isolate the Schedulers Runtime

## Work

Isolate C32 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Preserve batch scheduling, workflow scheduling, and their results.
Use named interfaces for scheduled work in another Runtime.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Realization inventory

C32 groups the batch scheduler role C41 and workflow scheduler role
C42. The Studio ownership inventory has no executable paths for
these three declared Components. The scheduler claims and role
provider checks are formal witnesses.

Stage 1 records the reserved group as peer-closed at Layer 2.
The Manifest declares zero process entry points and zero runtime
state. All six formal Group Spec tests passed.

## Local Release

C63 run `stage1-4128-main` qualified
`a26ed61487d2f3d3d156f1bf24327087fd86554b`. Preflight, Static,
Dev E2E, and packaged smoke passed on that source. Static required
Import Ownership and Manifest Code Access.

The first Dev E2E attempt passed 122 browser cases. Continue
reran the failed Builder Run case on the same source. Its passing
result completed the browser gate. Packaged smoke reused the
Dev E2E database.

Image
`sha256:bb6dd7340202d91c016e5e79c7f096914888ec6a926a6320514b29031b7a8c9f`
replaced the previous runtime on port `7777`. MCP reached Ready at
`2026-11-30T07:32:22.345+00:00`. Workbench SQL returned 56,030
Atoms, including 50,303 Archived. Studio reported zero ingestion
issues and admitted AN-S-3070@6 as Active.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4128-main.md`
records the source, gates, and running container. C63 reported
`completed_with_cleanup_pending` for retained test images and
a container with unproven Project ownership.
