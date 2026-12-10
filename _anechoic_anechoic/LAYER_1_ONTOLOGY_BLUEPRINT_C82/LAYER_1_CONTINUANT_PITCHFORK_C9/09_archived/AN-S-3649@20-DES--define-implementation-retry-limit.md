---
atom_family: SPEC
atom_id: AN-S-3649
container:
  component: C9
tier: 3
context:
  viewpoint: DES
state:
  status: archived
  version: 20
  updated_at: 2026-10-29 09:39:47 +0400
---
## Summary

Define Implementation Retry Limit

## Claim scope

Implementation Retry Limit values in an Implementation Workflow Run.

## Claim

Implementation Retry Limit **means** the maximum number of additional fix-and-evaluate rounds permitted **after** the initial failed Evaluation **in** one Implementation Workflow Run.

- its value **must** be an integer **`>=0`**.
- a value **`=0`** permits no retry **after** the initial failure.
- the limit does **not** grant permission **to** repair, change authority, **or** bypass an applicable confidence threshold.

### Formal claim

```text
Entity/Object/Occurrent/Execution/Workflow Run.Implementation Retry Limit[int]{1}
```

## Details
