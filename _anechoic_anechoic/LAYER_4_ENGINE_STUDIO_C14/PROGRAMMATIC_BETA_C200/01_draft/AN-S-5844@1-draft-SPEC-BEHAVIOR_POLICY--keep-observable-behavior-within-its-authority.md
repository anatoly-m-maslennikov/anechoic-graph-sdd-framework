---
atom_family: SPEC
atom_id: AN-S-5844
container:
  component: C200
tier: 2
context:
  template: behavior_policy
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:08.320203+00:00'
---

## Summary

Keep observable behavior within its authority

## Purpose

Bind each consequential source effect to the exact Endpoint and reviewed
Contract or Boundary. Compare the operation and its operands. An unbound
call or unresolved operand remains unverified. Check new evidence against
the governing rule before admitting it.

## Formal Policy

```lean
import Policies.DeclaredBehavior

#check FormalSpec.DeclaredBehavior.verdict
```
