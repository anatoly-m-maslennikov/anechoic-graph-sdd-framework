---
atom_family: TKT
atom_id: AN-T-4124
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

Isolate the Connector Tools Runtime

## Work

Isolate C17 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Expose the current Connector Tool operations through their declared
interface and preserve the request and result contracts.

## Current boundary

C17 reserves the connector storage contract from AN-S-2471@14.
There is no executable C17 Package in Programmatic and no
Connector Tools entry in the Studio tool catalog. Stage 1 assigns
Runtimes to executable Components. C17 remains a reserved,
peer-open Component at layer 2 under C15.

AN-S-3053@7 has empty code imports, exports, server entry points,
and state access. AN-S-3056@72 keeps native lifecycle operations
with C16. AN-S-2481@26 keeps target selection and sequencing with C18.

The Spec Engine accepted the C17 group contract with zero roles
and zero entries. The catalog still exposes the lifecycle operations.

## Local Release

C63 run `stage1-4124-main` qualified source
`7756676d1a915529d86e9c46a4c03626e872c256`. Preflight, Static,
Dev E2E, and packaged smoke passed on that source. Static ran
Import Ownership and Manifest Code Access. Dev E2E passed
71 MCP calls and 123 Playwright cases.

The first Dev E2E attempt exposed a Builder Run test race.
The test now attributes a response to the edit that observed
its request. All 36 focused runs passed before C63 continued.

Image
`sha256:21a73f815c72b3d0cbd53e09563b26c4c236a70c08346cec55fe71dbb000f707`
replaced the previous image on port `7777`. MCP reached Ready
at `2026-11-30T04:42:12.363Z`. A separate Workbench query returned
55,999 Atoms, including 50,273 Archived, with zero ingestion issues.
The live document for AN-S-3053@7 reported Active and Archive complete.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4124-main.md`
records the source, gate proofs, and running container. C63 reported
`completed_with_cleanup_pending`. The retained resources include the
same test images and container with unproven Project ownership that
the previous release recorded.

## Definition of Done

- The Manifest declares the reserved boundary. C17 has zero
  executable imports, dependencies, entry points, and runtime state.
- The existing lifecycle calls preserve their public contracts.
  AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
