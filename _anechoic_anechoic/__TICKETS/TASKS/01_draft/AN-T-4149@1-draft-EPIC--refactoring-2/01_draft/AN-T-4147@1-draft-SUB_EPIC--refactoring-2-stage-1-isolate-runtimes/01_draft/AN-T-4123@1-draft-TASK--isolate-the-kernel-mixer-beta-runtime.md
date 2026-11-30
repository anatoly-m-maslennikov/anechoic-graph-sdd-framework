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

Manifest publication and the C63 Local Release receipt are pending.

## Definition of Done

- This Runtime builds and starts independently with zero
  cross-Runtime implementation imports or package dependencies.
- Its declared calls work across processes and preserve public
  behavior. AN-T-4141 verifies the realized call graph and peer policy.
- C63 Local Release succeeds on the exact Studio candidate. Record
  the candidate identity and Local Release receipt in this Task.
