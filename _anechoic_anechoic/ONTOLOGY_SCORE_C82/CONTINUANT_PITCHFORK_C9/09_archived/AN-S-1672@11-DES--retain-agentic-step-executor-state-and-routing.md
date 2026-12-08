---
atom_family: SPEC
atom_id: AN-S-1672
container:
  component: C9
tier: 2
context:
  viewpoint: DES
state:
  status: archived
  version: 11
  updated_at: 2026-10-24 10:48:25 +0400
---
## Summary

Retain Agentic Step executor state **and** routing

# Summary

Retain Agentic Step executor state **and** routing

## Scope

execution coordination during dispatch **or** resumption of an Agentic Step, involving the executor together with the participating session **or** separate Agent context.

## Claim

the executor **must** retain execution state **and** select subsequent Steps from the Workflow's declared transitions. the participating session **or** separate Agent context performs the requested Action; it need **not** reconstruct **or** remember what the Workflow will do next.

## Details
