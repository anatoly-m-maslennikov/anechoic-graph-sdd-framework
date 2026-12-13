---
atom_family: SPEC
atom_id: AN-S-5846
container:
  component: C200
tier: 2
context:
  template: behavior_policy
  viewpoint: SWE
state:
  status: draft
  version: 1
  updated_at: '2026-12-13T16:08:08.872711+00:00'
---

## Summary

Deliver every failure to the caller

## Purpose

Return one failure report per failed invocation. Preserve every reported
error, warning, and confirmed effect. A lost acknowledgement leaves the
effect unknown unless independent evidence resolves it.

## Formal Policy

```lean
import Policies.ErrorDelivery

#check @FormalSpec.Graph.error_is_returned
```
