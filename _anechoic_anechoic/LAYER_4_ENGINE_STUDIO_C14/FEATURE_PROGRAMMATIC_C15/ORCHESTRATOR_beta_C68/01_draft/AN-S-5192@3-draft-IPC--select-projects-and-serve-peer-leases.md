---
atom_family: SPEC
atom_id: AN-S-5192
container:
  component: C68
tier: 1
context:
  viewpoint: SWD/INTERNAL_API/IPC
relations:
  IS_REPLACEMENT_FOR:
  - AN-S-5192@2
state:
  status: draft
  version: 3
  updated_at: '2026-12-02T09:19:23.033383+00:00'
---

## Summary

Select Projects and serve peer leases

## Claim

In shared mode, select Projects and serve status and leases over a private
Unix socket. Keep leases with the owner and release them at request end.

## Details

### Reuse the existing Unix-socket serving stack

For AN-T-4206, evaluate the Starlette and Uvicorn serving pattern used by
C91 for C68's hand-written HTTP handler. Preserve socket permissions,
request limits, owner leases, and worker startup, shutdown and recovery.
Compare existing callers on the same Project fixtures. Evaluate an
orchestrator that changes worker or recovery ownership as a parallel Beta.
