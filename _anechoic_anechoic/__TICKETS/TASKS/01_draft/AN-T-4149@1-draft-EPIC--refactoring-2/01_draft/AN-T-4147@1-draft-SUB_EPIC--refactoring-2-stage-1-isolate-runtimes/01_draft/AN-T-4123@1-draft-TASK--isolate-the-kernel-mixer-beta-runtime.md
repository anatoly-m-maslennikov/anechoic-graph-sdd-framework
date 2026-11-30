---
atom_family: TKT
atom_id: AN-T-4123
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

Isolate the Kernel Mixer Beta Runtime

## Work

Isolate C67 from every other Runtime in Stage 1. Declare its entry
point, state owner, named call contracts, layer and peer policy.

Host C71 Database Server Beta inside C67. Keep database queries,
batch writes and publication transactions behind the declared C67
interface. Use the current implementation.

## Runtime contract

C67 is a peer-closed Runtime at layer 1 under C15. C71 runs
inside C67 as a peer-closed Component at layer 0. C68 starts the
Database Server process for one Project instance and Manifest digest.
It calls the server over a private Unix socket.

The entry point is
`FEATURE_PROGRAMMATIC.KERNEL_MIXER_beta_C67.DATABASE_SERVER_beta_C71.DATABASE_SERVER_beta_C71__shared`.
AN-S-3332 declares the health, query, publication, reuse, and
artifact read contracts. C71 owns the database and publishes the
accepted generation with its checkpoint.

C71 validates the wire descriptor through a shared C15 binding
contract before storage. The Spec Engine uses the same validation
before it binds the Model. The Spec Engine owns Model execution.

## Verification

C71 passed 35 focused regression tests for private-socket queries,
generation publication, restart, Archive, native ingestion, and
Spec snapshots. A fresh process validated a Model descriptor and
loaded only C67, C30 adapters, and the shared binding contract.

Commit `b276539448` enabled Import Ownership and Manifest Code
Access for Static. Import Ownership and 40 focused tests passed
in an isolated checkout. Manifest Code Access passed with the
proposed grants. The fixture fixes resolved 13 Python imports.
The check reports one dynamic TypeScript compiler override.

The published Manifests passed both import checks on the sealed
candidate. Eleven C67 process and Model tests passed against that
checkout. The published Solution pins passed six Console claim
tests and 21 Graph tests.

## Local Release

C63 run `stage1-4123-main` qualified source
`63084163df9555db66fa9d9edbb9129f2007c4d4`.
Preflight, Static, Dev E2E, and packaged smoke passed on that
source. Static ran Import Ownership and Manifest Code Access.
Packaged smoke reused the Dev E2E database.

Image
`sha256:32d92c6b13b16d09664e3bdb04d4633fb4e6134a78898eeb079791ee5d4df85f`
replaced the previous image on port `7777`. MCP reached Ready
at `2026-11-30T04:07:03.353Z`. A separate Workbench SQL check
returned 55,998 Atoms, including 50,272 Archived, with zero
ingestion issues.

Receipt `.anechoic_runtime/simple_local_release/reports/stage1-4123-main.md`
records the source, gate proofs, and running container. C63
reported `completed_with_cleanup_pending` again after a cleanup
retry. The same container remained healthy. C63 retained images
in use and resources with unproven Project ownership.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
