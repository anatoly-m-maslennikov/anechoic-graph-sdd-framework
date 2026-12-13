---
atom_family: SPEC
atom_id: AN-S-5849
container:
  component: C200
tier: 2
context:
  template: behavior_policy
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:09.387432+00:00'
---

## Summary

Prove any declared idempotency

## Purpose

An Endpoint that claims idempotency declares equivalent requests and the
observed state. Prove that an equivalent later request preserves that state
after the first request. The claim gives no permission to replay or retry
automatically.

## Formal Policy

```lean
import Policies.Idempotency

#check @FormalSpec.Idempotency.guarantee
```
