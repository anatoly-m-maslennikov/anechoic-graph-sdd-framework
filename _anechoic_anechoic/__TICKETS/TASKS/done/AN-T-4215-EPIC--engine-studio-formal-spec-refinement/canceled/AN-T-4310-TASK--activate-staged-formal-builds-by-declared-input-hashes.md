---
atom_family: TKT
atom_id: AN-T-4310
container:
  atom: AN-T-4215
priority: 2
context:
  template: task
  label: Task
state:
  status: canceled
  version: 1
  updated_at: '2026-12-04T19:21:42.982607+00:00'
---
## Summary

Activate staged formal builds by declared input hashes

## Work

At activation compare the staged build's declared input hashes with the current values for those inputs. Activate the staged build when the hashes match. A change to the Project Manifest outside those inputs requires no formal rebuild or revalidation. If a declared input changes, keep the active basis and use the existing scheduling rule for the changed input.

## Done when

The Lean Draft keeps an eligible staged build across an unrelated Manifest reload and activates it on matching declared hashes. Controls refuse activation when a declared input changes and preserve existing scope and stage receipts. The check schedules no retry for unchanged failed work.
