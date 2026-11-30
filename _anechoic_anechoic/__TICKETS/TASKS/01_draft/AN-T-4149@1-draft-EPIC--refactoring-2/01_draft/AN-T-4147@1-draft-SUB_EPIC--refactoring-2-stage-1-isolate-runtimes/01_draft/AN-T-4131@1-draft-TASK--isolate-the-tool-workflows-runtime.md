---
atom_family: TKT
atom_id: AN-T-4131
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

Isolate the Tool Workflows Runtime

## Work

Isolate C18 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep existing Tool Workflow invocation and results. Call the
required Tool Runtimes through their declared contracts.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Realization inventory

C18 owns logical Tool policy under AN-S-2481@26 and independent
Action sequencing under AN-S-2422@12. The Studio ownership
inventory lists no C18 executable path or Workflow entry point.
The older ATOM_CREATE and REPLACE_ATOM delivery paths are absent.
The logical connector contract in AN-S-2564@15 awaits delivery.

Stage 1 records C18 as a reserved Layer 3, peer-open component
with zero process entry points and zero runtime state. Existing
native Atom Lifecycle requests reach the C31 worker through the
Kernel's JSON Lines process contract. AN-S-3056@73 declares the
native lifecycle interface.

Two focused tests passed. Native revision promotion archived the
pinned predecessor. A Ticket cascade retained the completed
effect and stopped at the first failed Action.

## Local Release

C63 run `stage1-4131-main` qualified
`262b3f063780bb070567e502feda448d1a1a41a4`. Preflight, Static,
Dev E2E, and packaged smoke passed on that source. Static required
Import Ownership and Manifest Code Access. All 123 browser cases
passed on the first attempt. Packaged smoke reused the Dev E2E
database.

Image
`sha256:b28268470a63c6f98c03ce38dcd2191ad8aabba61377351a0ec45405070ff8ab`
replaced the previous runtime on port `7777`. MCP reached Ready at
`2026-11-30T08:30:31.753+00:00`. Workbench SQL returned 56,033
Atoms, including 50,306 Archived. Studio reported zero ingestion
issues and admitted AN-S-3057@7 as Active.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4131-main.md`
records the gates, source, image, and running container. C63 reported
`completed_with_cleanup_pending` for retained test images and a
container with unproven Project ownership.
