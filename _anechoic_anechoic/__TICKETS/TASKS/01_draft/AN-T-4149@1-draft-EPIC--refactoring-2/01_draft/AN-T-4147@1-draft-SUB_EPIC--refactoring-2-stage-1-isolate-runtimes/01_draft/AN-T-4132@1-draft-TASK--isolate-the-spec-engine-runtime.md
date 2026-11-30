---
atom_family: TKT
atom_id: AN-T-4132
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

Isolate the Spec Engine Runtime

## Work

Isolate C75 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Keep Model and Structure compilation and Formal Spec operations
available through named call contracts. Verify representative
build and Formal Spec requests.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.

## Runtime boundary

AN-S-3395@11 declares C75 as Layer 3, peer-open. C75 compiles
Model and Structure, projects Concern Trees, and serves Formal
Spec operations. C53 serves Project admission, Model binding,
and Code Access through named processes within C75.

Console uses C75 to prepare workflow models and C53 to check
Code Access. The graph cache includes the checker and client
identity. Project Tools requests the Structure snapshot through
C75 while retaining local folder classification.

The standalone Model generator uses C16's legacy selection and
atomic output process. C30 owns shared MCP blacklist validation.
The C15 shared Formal Model helpers and runtime clients stay
available without imports between Runtime implementations.

## Verification

Seven C75 entry modules loaded with foreign implementation
imports blocked. The Studio production import scan found zero
implementation imports across C75. Import Ownership passed and
the published Manifest Code Access scan reported zero denials.

The existing Model subprocess fixture verified compiled, reused,
fallback, and rejected candidates. C93 passed 21 tests. The
workflow suite passed 11 tests and 37 subtests with Lean.
Structure and Component folder results matched in-process results.

AN-S-5015@5 pins AN-S-3065@45 and AN-S-3067@48 for the Model
ingestion witness. Its exact ANSWERS link was updated in source
and its predecessor was archived. Workbench confirmed the link.
The exact formal outcomes test passed with that revision and
verified all four real subprocess outcomes.

## Local Release

C63 run `stage1-4132-main` qualified
`288249bc817aaedb296b78177c29bc6307da4aa8`. Preflight, Static,
Dev E2E, and packaged smoke passed on that source. Static required
Import Ownership and Manifest Code Access. All 123 browser cases
passed on the first attempt. Packaged smoke reused the Dev E2E
database.

Image
`sha256:05d65ebd21242b05a98c0f84b201d03a389cb50607f5a2cc8841375741a0900c`
replaced the previous runtime on port `7777`. MCP reached Ready at
`2026-11-30T09:30:16.990+00:00`. Workbench SQL returned 56,045
Atoms, including 50,318 Archived. Studio reported zero ingestion
issues and admitted AN-S-3395@11 as Active.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4132-main.md`
records the gates, source, image, and running container. C63 reported
`completed_with_cleanup_pending` for retained test images and a
container with unproven Project ownership.

AN-T-4141 verifies the call-layer policy, including existing Kernel
calls to the Spec Engine.
