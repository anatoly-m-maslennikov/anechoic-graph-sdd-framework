---
atom_family: TKT
atom_id: AN-T-4130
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

Isolate the Action Engine Runtime

## Work

Isolate C34 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep action dispatch and execution results behind its declared
interface. Exercise one existing action through that interface.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Realization inventory

C34 is a reserved Layer 2, peer-closed component. AN-S-1214@7
specifies service-control obligations. The launcher and registry
specified by AN-S-1040@28 are absent from the current Studio source
and tool registry. C34 declares zero process entry points and zero
runtime state.

The native Atom Lifecycle interface is declared in AN-S-3056@73.
The warm Workers Beta process sent an indexed Task Draft request
through the C31 lifecycle worker in a temporary Project. The tool
returned the exact Draft Ref and matching projection delta hash.
Both focused warm-worker tests passed.

## Local Release

C63 run `stage1-4130-main` qualified
`ea05017fbf82a73d11fd4664334c9ba361294d2b`. Preflight, Static,
Dev E2E, and packaged smoke passed on that source. Static required
Import Ownership and Manifest Code Access. All 123 browser cases
passed on the first attempt. Packaged smoke reused the Dev E2E
database.

Image
`sha256:3ec06368b2a7f04d29add3b9bb2f68f272eea8feb77922675efbda5a30e2a73f`
replaced the previous runtime on port `7777`. MCP reached Ready
at `2026-11-30T08:12:00.321+00:00`. Workbench SQL returned 56,032
Atoms, including 50,305 Archived. Studio reported zero ingestion
issues and admitted AN-S-3068@7 as Active.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4130-main.md`
records the gates, source, image, and running container. C63 reported
`completed_with_cleanup_pending` for retained test images and a
container with unproven Project ownership.
