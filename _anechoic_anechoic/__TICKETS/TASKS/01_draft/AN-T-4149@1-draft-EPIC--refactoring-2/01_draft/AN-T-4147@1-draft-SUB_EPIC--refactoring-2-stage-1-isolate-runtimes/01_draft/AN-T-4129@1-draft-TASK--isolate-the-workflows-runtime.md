---
atom_family: TKT
atom_id: AN-T-4129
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

Isolate the Workflows Runtime

## Work

Isolate C33 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep workflow execution and results available through a declared
interface. Exercise one existing workflow across Runtimes.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Realization inventory

C33 is a reserved Layer 2, peer-closed group. The Studio ownership
inventory has no executable paths for C33. Its Manifest declares
zero process entry points and zero runtime state.

C18 owns logical Tool policy and independent Atom Action sequencing.
The existing Atom Lifecycle interface uses the C31 worker over the
Kernel's JSON Lines process contract. AN-S-3056@73 declares the
native lifecycle interface.

In a temporary Project, the real MCP Backend created a SPEC Draft,
finalized it to Ready, and activated it through the Kernel and C31
worker. The focused process test also verified publication in the
projection, stale Model pin rejection, and handling of a lost
worker response. Both focused tests passed.

Two older status-pin cases in C21 stop during fixture setup.
Their source path resolves under the Studio folder. The pinned
Atoms are under the Project root. This failure predates the C33
Manifest change.

## Local Release

C63 run `stage1-4129-main` qualified
`49ac071c2f8c361a13f661c9527d0b06c1efeb34`. Preflight, Static,
Dev E2E, and packaged smoke passed on that source. Static required
Import Ownership and Manifest Code Access.

The first Dev E2E attempt passed 122 browser cases. C63 Continue
reran the Builder Run case on the same source. The passing result
completed the browser gate. Packaged smoke reused the
Dev E2E database.

Image
`sha256:4bd32b3e592f2eebf50aa11383002e07cfdb80d3f5745f6029d4b3e1ab24feb4`
replaced the previous runtime on port `7777`. MCP reached Ready
at `2026-11-30T07:54:28.999+00:00`. Workbench SQL returned 56,031
Atoms, including 50,304 Archived. Studio reported zero ingestion
issues and admitted AN-S-3072@6 as Active.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4129-main.md`
records the gates, source, image, and running container. C63 reported
`completed_with_cleanup_pending` for retained test images and a
container with unproven Project ownership.
